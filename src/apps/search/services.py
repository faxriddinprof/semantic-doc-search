"""Qidiruv biznes logikasi: so'rovni engine'ga uzatadi va natijalarni
UI uchun tayyor ko'rinishga (fayl, sahifa, parcha, foiz) keltiradi."""

import time
from dataclasses import dataclass

import numpy as np

from apps.core import ml
from apps.search.index import get_search_index

MAX_QUERY_CHARS = 500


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
    """Top-k natija, o'xshashlik foizi bo'yicha kamayish tartibida.

    Tartib va foiz bitta balldan (reranker logit -> sigmoid) olinadi — engine kafolati.
    """
    started = time.perf_counter()
    query = " ".join(query.split())[:MAX_QUERY_CHARS]
    index = get_search_index()
    if not query or index is None:
        return SearchResponse(query, [], 0, 0)

    allowed = None
    if document_ids:
        allowed = np.isin(index.document_ids, document_ids)
        if not allowed.any():
            return SearchResponse(query, [], 0, 0)

    position = {chunk_id: i for i, chunk_id in enumerate(index.corpus.ids)}
    results = []
    for hit in ml.get_search_engine().search(index.corpus, query, allowed=allowed):
        row = position[hit.chunk_id]
        if allowed is not None and not allowed[row]:
            continue
        doc_id = int(index.document_ids[row])
        results.append(
            SearchResult(
                document_id=doc_id,
                document_title=index.titles.get(doc_id, ""),
                page_number=index.page_numbers[row],
                text=index.display_texts[row],
                similarity_percent=round(hit.final_score, 1),
            )
        )
    took_ms = round((time.perf_counter() - started) * 1000)
    searched = int(allowed.sum()) if allowed is not None else len(index.corpus)
    return SearchResponse(query, results, took_ms, searched)
