"""ML modellar registri — Django va engine orasidagi yagona ko'prik.

Modellar og'ir (har biri ~2.3 GB xotira, yuklash bir necha soniya), shuning uchun har
bir jarayonda (web, worker) BIR MARTA, birinchi kerak bo'lganda yuklanadi va qayta
ishlatiladi. Qulf (lock) — bir vaqtda kelgan ikki so'rov modelni ikki marta yuklamasligi
uchun. Sozlamalar faqat settings.SEARCH_ENGINE dan olinadi.
"""

import logging
import threading
from collections.abc import Callable
from functools import wraps

from django.conf import settings

from engine.ranking import CrossEncoderReranker
from engine.retrieval import SentenceTransformerEmbedder
from engine.search import SearchConfig, SearchEngine

logger = logging.getLogger(__name__)


def _singleton[T](factory: Callable[[], T]) -> Callable[[], T]:
    """Thread-safe lazy singleton (double-checked locking).

    Har singleton'ning O'Z qulfi bor: get_search_engine() ichida get_embedder()
    chaqiriladi — umumiy (qayta kirib bo'lmaydigan) qulf deadlock beradi.
    """
    instance: list[T] = []
    lock = threading.Lock()

    @wraps(factory)
    def get() -> T:
        if not instance:
            with lock:
                if not instance:
                    instance.append(factory())
        return instance[0]

    get.cache_clear = instance.clear  # type: ignore[attr-defined]  # testlar uchun
    return get


def _config() -> dict:
    return settings.SEARCH_ENGINE


@_singleton
def get_embedder() -> SentenceTransformerEmbedder:
    cfg = _config()
    return SentenceTransformerEmbedder(
        cfg["EMBEDDING_MODEL"], device=cfg["DEVICE"], cache_dir=str(cfg["MODELS_DIR"])
    )


@_singleton
def get_reranker() -> CrossEncoderReranker | None:
    cfg = _config()
    if not cfg["RERANKER_ENABLED"]:
        logger.info("Reranker o'chirilgan (RERANKER_ENABLED=0)")
        return None
    return CrossEncoderReranker(
        cfg["RERANKER_MODEL"], device=cfg["DEVICE"], cache_dir=str(cfg["MODELS_DIR"])
    )


@_singleton
def get_search_engine() -> SearchEngine:
    cfg = _config()
    reranker = get_reranker()
    return SearchEngine(
        get_embedder(),
        reranker,
        SearchConfig(
            top_k=cfg["TOP_K"],
            candidates_k=cfg["CANDIDATES_K"],
            rerank_k=cfg["RERANK_K"],
            use_reranker=reranker is not None,
        ),
    )
