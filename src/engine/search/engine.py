"""Bosqichlarni bitta oqimga yig'uvchi qidiruv dvigateli.

    indekslash:  PDF -> sahifalar -> normalizatsiya -> parchalar -> vektorlar
    qidiruv:     so'rov -> normalizatsiya -> dense + BM25 -> RRF -> rerank -> top-k

`SearchEngine` — modellar va qidiruv sozlamalari; korpusni (corpus.py) o'zida saqlamaydi,
shuning uchun bitta dvigatel bilan turli korpuslarni (masalan, baholashda) qidirish mumkin.
"""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from engine.ranking.reranker import Reranker
from engine.ranking.scoring import cosine_percent, rerank_percent
from engine.retrieval.dense import Embedder
from engine.retrieval.fusion import reciprocal_rank_fusion
from engine.schemas import ScoredCandidate
from engine.search.corpus import Corpus
from engine.text import normalize_text


@dataclass(frozen=True)
class SearchConfig:
    top_k: int = 10
    candidates_k: int = 50  # har bir retriever'dan nechta nomzod olinadi
    rerank_k: int = 10  # reranker eng qimmat bosqich: k=10 da sifat to'yinadi (CALIBRATION.md)
    use_lexical: bool = True
    use_reranker: bool = True
    cosine_floor: float = 0.0  # reranker o'chiq bo'lganda foiz kalibrlash


class SearchEngine:
    def __init__(
        self,
        embedder: Embedder,
        reranker: Reranker | None = None,
        config: SearchConfig | None = None,
    ) -> None:
        self.embedder = embedder
        self.reranker = reranker
        self.config = config or SearchConfig()

    # --- Indekslash ---------------------------------------------------------
    def embed_passages(self, texts: Sequence[str]) -> np.ndarray:
        return self.embedder.embed_documents(list(texts))

    # --- Qidiruv ------------------------------------------------------------
    def retrieve(
        self,
        corpus: Corpus,
        query: str,
        *,
        allowed: np.ndarray | None = None,
        config: SearchConfig | None = None,
    ) -> "Retrieval":
        """1-bosqich: arzon retriever'lar (dense + BM25) va RRF bilan nomzodlar.

        Alohida metod — baholashda har bosqich hissasini o'lchash uchun ham kerak.
        `allowed` — bool niqob (masalan, faqat tanlangan hujjatlar parchalari).
        """
        cfg = config or self.config
        query_norm = normalize_text(query)
        query_model = query_norm if corpus.model_text_normalized else query.strip()

        # Dense: kosinus = skalyar ko'paytma (vektorlar normallangan)
        query_vec = self.embedder.embed_queries([query_model])[0]
        dense = corpus.embeddings @ query_vec
        lexical = corpus.lexical.scores(query_norm) if cfg.use_lexical else None
        if allowed is not None:
            dense = np.where(allowed, dense, -np.inf)
            if lexical is not None:
                lexical = np.where(allowed, lexical, 0.0)

        dense_top = _top_indices(dense, cfg.candidates_k)
        rankings = [dense_top]
        if lexical is not None:
            rankings.append(_top_indices(lexical, cfg.candidates_k, positive_only=True))
        fused = reciprocal_rank_fusion(rankings)[: cfg.rerank_k]
        return Retrieval(
            query_model=query_model,
            dense=dense,
            lexical=lexical,
            dense_top=dense_top,
            candidates=[idx for idx, _ in fused],
        )

    def search(
        self,
        corpus: Corpus,
        query: str,
        *,
        allowed: np.ndarray | None = None,
        config: SearchConfig | None = None,
    ) -> list[ScoredCandidate]:
        cfg = config or self.config
        if not query.strip() or not len(corpus):
            return []
        r = self.retrieve(corpus, query, allowed=allowed, config=cfg)

        # 2-bosqich — yakuniy ball: reranker (bo'lsa) yoki kosinus. Tartib VA foiz shundan.
        rerank_scores: list[float | None] = [None] * len(r.candidates)
        if cfg.use_reranker and self.reranker is not None:
            passages = [corpus.texts[i] for i in r.candidates]
            rerank_scores = list(self.reranker.score(r.query_model, passages))
            finals = [rerank_percent(s) for s in rerank_scores]
        else:
            finals = [
                cosine_percent(float(r.dense[i]), floor=cfg.cosine_floor) for i in r.candidates
            ]

        results = [
            ScoredCandidate(
                chunk_id=corpus.ids[idx],
                dense_score=float(r.dense[idx]),
                lexical_score=float(r.lexical[idx]) if r.lexical is not None else None,
                rerank_score=rerank_scores[pos],
                final_score=finals[pos],
            )
            for pos, idx in enumerate(r.candidates)
        ]
        # Teng foizda (yaxlitlash) — kosinus bo'yicha, tartib barqaror bo'lishi uchun
        results.sort(key=lambda c: (c.final_score, c.dense_score), reverse=True)
        return results[: cfg.top_k]


@dataclass
class Retrieval:
    query_model: str  # modelga berilgan so'rov ko'rinishi
    dense: np.ndarray  # barcha parchalar uchun kosinus
    lexical: np.ndarray | None  # barcha parchalar uchun BM25
    dense_top: list[int]  # faqat dense bo'yicha tartib
    candidates: list[int]  # RRF bo'yicha tartiblangan nomzodlar


def _top_indices(scores: np.ndarray, k: int, positive_only: bool = False) -> list[int]:
    k = min(k, len(scores))
    if k <= 0:
        return []
    top = np.argpartition(-scores, k - 1)[:k]
    top = top[np.argsort(-scores[top])]
    if positive_only:
        top = top[scores[top] > 0]
    else:
        top = top[np.isfinite(scores[top])]
    return [int(i) for i in top]
