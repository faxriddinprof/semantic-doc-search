"""Qidiruv biznes logikasi: so'rovni engine'ga uzatadi va natijalarni
UI uchun tayyor ko'rinishga (fayl, sahifa, parcha, foiz) keltiradi."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SearchResult:
    document_id: int
    document_title: str
    page_number: int
    text: str
    similarity_percent: float


def search(*, query: str, document_ids: list[int] | None = None) -> list[SearchResult]:
    raise NotImplementedError
