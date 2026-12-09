"""③ Sahifa matnini parchalarga bo'lish.

Qoidalar: parcha sahifa chegarasidan chiqmaydi (sahifa raqami aniq bo'lishi uchun),
gap chegarasida bo'linadi, ~200-300 token, 1-2 gap overlap bilan.
"""

from collections.abc import Iterable

from engine.types import ChunkData, PageText


def chunk_pages(
    pages: Iterable[PageText],
    max_words: int = 220,
    overlap_sentences: int = 1,
) -> list[ChunkData]:
    raise NotImplementedError
