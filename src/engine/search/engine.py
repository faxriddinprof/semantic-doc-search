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
from engine.schemas import Candidate, ScoredCandidate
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
        prepared = self.prepare_query(query, model_text_normalized=corpus.model_text_normalized)

        # Dense: kosinus = skalyar ko'paytma (vektorlar normallangan)
        dense = corpus.embeddings @ prepared.vector
        lexical = corpus.lexical.scores(prepared.text_norm) if cfg.use_lexical else None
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
            query_model=prepared.text_model,
            dense=dense,
            lexical=lexical,
            dense_top=dense_top,
            candidates=[idx for idx, _ in fused],
        )

    def prepare_query(self, query: str, *, model_text_normalized: bool = True) -> "PreparedQuery":
        """So'rovni bir marta normallab, vektorlaydi — barcha retriever'lar shundan foydalanadi."""
        query_norm = normalize_text(query)
        query_model = query_norm if model_text_normalized else query.strip()
        vector = self.embedder.embed_queries([query_model])[0]
        return PreparedQuery(text_norm=query_norm, text_model=query_model, vector=vector)

    def rank(
        self,
        query_model: str,
        candidates: Sequence[Candidate],
        *,
        config: SearchConfig | None = None,
    ) -> list[ScoredCandidate]:
        """2-bosqich — yakuniy ball: reranker (bo'lsa) yoki kosinus. Tartib VA foiz shundan.

        Nomzodlar manbasidan mustaqil: xotiradagi korpus ham, pgvector ham shu metodni chaqiradi.
        """
        cfg = config or self.config
        candidates = list(candidates)[: cfg.rerank_k]
        if not candidates:
            return []
        rerank_scores: list[float | None] = [None] * len(candidates)
        if cfg.use_reranker and self.reranker is not None:
            rerank_scores = list(self.reranker.score(query_model, [c.text for c in candidates]))
            finals = [rerank_percent(s) for s in rerank_scores]
        else:
            finals = [cosine_percent(c.dense_score, floor=cfg.cosine_floor) for c in candidates]

        results = [
            ScoredCandidate(
                chunk_id=c.chunk_id,
                dense_score=c.dense_score,
                lexical_score=c.lexical_score,
                rerank_score=rerank_scores[pos],
                final_score=finals[pos],
            )
            for pos, c in enumerate(candidates)
        ]
        # Teng foizda (yaxlitlash) — kosinus bo'yicha, tartib barqaror bo'lishi uchun
        results.sort(key=lambda c: (c.final_score, c.dense_score), reverse=True)
        return results[: cfg.top_k]

    def search(
        self,
        corpus: Corpus,
        query: str,
        *,
        allowed: np.ndarray | None = None,
        config: SearchConfig | None = None,
    ) -> list[ScoredCandidate]:
        """Xotiradagi korpus bo'yicha to'liq qidiruv (baholash va testlar uchun)."""
        cfg = config or self.config
        if not query.strip() or not len(corpus):
            return []
        r = self.retrieve(corpus, query, allowed=allowed, config=cfg)
        candidates = [
            Candidate(
                chunk_id=corpus.ids[idx],
                text=corpus.texts[idx],
                dense_score=float(r.dense[idx]),
                lexical_score=float(r.lexical[idx]) if r.lexical is not None else None,
            )
            for idx in r.candidates
        ]
        return self.rank(r.query_model, candidates, config=cfg)


@dataclass(frozen=True)
class PreparedQuery:
    text_norm: str  # BM25 / FTS uchun
    text_model: str  # modelga beriladigan ko'rinish
    vector: np.ndarray  # L2-normallangan so'rov vektori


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
