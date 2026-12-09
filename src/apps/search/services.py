"""Qidiruv biznes logikasi: nomzodlarni PostgreSQL'dan oladi, yakuniy baholashni
engine'ga topshiradi va natijalarni UI ko'rinishiga keltiradi.

    1. dense    — pgvector, kosinus masofa, HNSW indeks           top-CANDIDATES_K
    2. leksik   — BM25: GIN indeks + SQL statistikasi              top-CANDIDATES_K
    3. RRF      — ikki ro'yxatni o'rinlar bo'yicha birlashtirish   top-RERANK_K
    4. rank     — engine: reranker logiti -> foiz; tartib ham shundan

Indeks xotirada saqlanmaydi: web va worker jarayonlari bitta manbani (DB) ko'radi,
yangi hujjat READY bo'lishi bilan qidiruvda qatnashadi.
"""

import time
from dataclasses import dataclass

from django.contrib.postgres.search import SearchQuery
from django.db import connection, transaction
from django.db.models import Avg, Count, F, Q, QuerySet
from pgvector.django import CosineDistance

from apps.core import ml
from apps.documents.models import Chunk, Document
from engine.retrieval import bm25_scores, reciprocal_rank_fusion, tokenize
from engine.schemas import Candidate

MAX_QUERY_CHARS = 500
# HNSW qidiruv kengligi: kattaroq — aniqroq, sekinroq (pgvector standarti 40)
HNSW_EF_SEARCH = 100


@dataclass(frozen=True, slots=True)
class SearchResult:
    document_id: int
    document_title: str
    page_number: int
    text: str
    similarity_percent: float


@dataclass(frozen=True, slots=True)
class SearchResponse:
    query: str
    results: list[SearchResult]
    took_ms: int
    searched_chunks: int


def search(*, query: str, document_ids: list[int] | None = None) -> SearchResponse:
    """Top-k natija, o'xshashlik foizi bo'yicha kamayish tartibida."""
    started = time.perf_counter()
    query = " ".join(query.split())[:MAX_QUERY_CHARS]
    chunks = _searchable_chunks(document_ids)
    searched = chunks.count()
    if not query or not searched:
        return SearchResponse(query, [], 0, searched)

    engine = ml.get_search_engine()
    cfg = engine.config
    prepared = engine.prepare_query(query)

    dense_ids = _dense_candidates(chunks, prepared.vector, cfg.candidates_k)
    lexical_ids = _lexical_candidates(chunks, prepared.text_norm, cfg.candidates_k)
    fused = [chunk_id for chunk_id, _ in reciprocal_rank_fusion([dense_ids, lexical_ids])]
    fused = fused[: cfg.rerank_k]

    rows = {
        row["id"]: row
        for row in Chunk.objects.filter(id__in=fused)
        .annotate(distance=CosineDistance("embedding", prepared.vector))
        .values("id", "text", "text_norm", "page_number", "document_id", "distance")
        .annotate(title=F("document__title"))
    }
    candidates = [
        Candidate(chunk_id=i, text=rows[i]["text_norm"], dense_score=1 - rows[i]["distance"])
        for i in fused
    ]
    results = [
        SearchResult(
            document_id=rows[hit.chunk_id]["document_id"],
            document_title=rows[hit.chunk_id]["title"],
            page_number=rows[hit.chunk_id]["page_number"],
            text=rows[hit.chunk_id]["text"],
            similarity_percent=round(hit.final_score, 1),
        )
        for hit in engine.rank(prepared.text_model, candidates)
    ]
    took_ms = round((time.perf_counter() - started) * 1000)
    return SearchResponse(query, results, took_ms, searched)


def _searchable_chunks(document_ids: list[int] | None) -> QuerySet[Chunk]:
    chunks = Chunk.objects.filter(document__status=Document.Status.READY)
    if document_ids:
        chunks = chunks.filter(document_id__in=document_ids)
    return chunks


def _dense_candidates(chunks: QuerySet[Chunk], vector, k: int) -> list[int]:
    """HNSW bo'yicha eng yaqin k ta parcha.

    Filtr (READY, tanlangan hujjatlar) bilan HNSW natijalari kamayib ketmasligi uchun
    pgvector'ning iterativ skanidan foydalaniladi (0.8+). SET LOCAL faqat shu
    tranzaksiyaga ta'sir qiladi.
    """
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute(f"SET LOCAL hnsw.ef_search = {HNSW_EF_SEARCH}")
            cursor.execute("SET LOCAL hnsw.iterative_scan = relaxed_order")
        return list(
            chunks.annotate(distance=CosineDistance("embedding", vector))
            .order_by("distance")
            .values_list("id", flat=True)[:k]
        )


def _lexical_candidates(chunks: QuerySet[Chunk], query_norm: str, k: int) -> list[int]:
    """BM25: GIN indeks mos parchalarni topadi, korpus statistikasi (N, df, o'rtacha
    uzunlik) SQL'da hisoblanadi, ball esa engine'dagi aynan o'sha formula bilan.

    PostgreSQL'ning ts_rank'i ishlatilmaydi: unda IDF yo'q — siyrak, ma'noli so'z bilan
    hamma joyda uchraydigan so'z bir xil og'irlikka ega bo'ladi (o'lchandi: MRR 0.845 -> 0.803).
    Katta korpusda keyingi qadam — BM25'ni DB ichida hisoblaydigan kengaytma (pg_search).
    """
    terms = set(tokenize(query_norm))
    if not terms:
        return []

    def ts(expr: str) -> SearchQuery:
        # Tokenlar faqat [a-z0-9] — tsquery sintaksisi uchun xavfsiz
        return SearchQuery(expr, search_type="raw", config="simple")

    stats = chunks.aggregate(
        n_docs=Count("id"),
        avg_len=Avg("lexical_length"),
        **{f"df_{t}": Count("id", filter=Q(search_vector=ts(t))) for t in terms},
    )
    matched = list(
        chunks.filter(search_vector=ts(" | ".join(sorted(terms)))).values_list("id", "lexical_text")
    )
    if not matched:
        return []
    scores = bm25_scores(
        terms,
        [text.split() for _, text in matched],
        doc_freq={t: stats[f"df_{t}"] for t in terms},
        n_docs=stats["n_docs"],
        avg_len=float(stats["avg_len"] or 0),
    )
    order = sorted(range(len(matched)), key=lambda i: (-scores[i], matched[i][0]))
    return [matched[i][0] for i in order[:k] if scores[i] > 0]
