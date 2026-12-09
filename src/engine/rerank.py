"""⑥b Nomzodlarni cross-encoder bilan qayta tartiblash (bge-reranker-v2-m3).

Cross-encoder so'rov va parchani birga o'qiydi, shuning uchun bi-encoder'dan
aniqroq, lekin sekinroq — faqat top-N nomzodga qo'llanadi.
"""

from typing import Protocol


class Reranker(Protocol):
    def score(self, query: str, passages: list[str]) -> list[float]:
        """Har bir parcha uchun xom (logit) ball."""
        ...
