"""Xotiradagi qidiruv indeksi.

Barcha READY hujjatlar parchalari vektorlari bitta numpy matritsaga yuklanadi
(bir necha ming parcha uchun to'liq hisoblash ~1 ms — alohida vektor DB kerak emas).
Har so'rovda arzon "imzo" so'rovi (READY hujjatlar soni, id yig'indisi, oxirgi
indeksatsiya vaqti) tekshiriladi: hujjat qo'shilsa/o'chirilsa indeks qayta yuklanadi.
Bu web va worker alohida jarayon bo'lsa ham to'g'ri ishlaydi (umumiy holat — DB).
"""

import logging
import threading
from dataclasses import dataclass

import numpy as np
from django.db.models import Count, Max, Sum

from apps.documents.models import Chunk, Document
from engine.search import Corpus

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SearchIndex:
    corpus: Corpus
    document_ids: np.ndarray  # har parcha qaysi hujjatga tegishli (allowed niqobi uchun)
    page_numbers: list[int]
    display_texts: list[str]  # foydalanuvchiga asl (normallanmagan) matn ko'rsatiladi
    titles: dict[int, str]


_lock = threading.Lock()
_cache: tuple[tuple, SearchIndex | None] | None = None


def get_search_index() -> SearchIndex | None:
    """Joriy indeks; qidiriladigan hujjat bo'lmasa — None."""
    global _cache
    signature = _signature()
    cached = _cache
    if cached is not None and cached[0] == signature:
        return cached[1]
    with _lock:
        if _cache is not None and _cache[0] == signature:
            return _cache[1]
        index = _build()
        _cache = (signature, index)
        return index


def clear_search_index() -> None:
    global _cache
    with _lock:
        _cache = None


def _signature() -> tuple:
    agg = Document.objects.filter(status=Document.Status.READY).aggregate(
        n=Count("id"), ids=Sum("id"), last=Max("indexed_at")
    )
    return agg["n"], agg["ids"], agg["last"]


def _build() -> SearchIndex | None:
    rows = list(
        Chunk.objects.filter(document__status=Document.Status.READY)
        .order_by("document_id", "page_number", "chunk_index")
        .values_list("id", "document_id", "page_number", "text", "text_norm", "embedding")
    )
    if not rows:
        return None
    ids, doc_ids, pages, texts, texts_norm, blobs = map(list, zip(*rows, strict=True))
    embeddings = np.vstack([np.frombuffer(bytes(b), dtype=np.float32) for b in blobs])
    titles = dict(Document.objects.filter(pk__in=set(doc_ids)).values_list("id", "title"))
    logger.info("Qidiruv indeksi qurildi: %d hujjat, %d parcha", len(titles), len(ids))
    return SearchIndex(
        corpus=Corpus(ids=ids, texts=texts_norm, texts_norm=texts_norm, embeddings=embeddings),
        document_ids=np.asarray(doc_ids),
        page_numbers=pages,
        display_texts=texts,
        titles=titles,
    )
