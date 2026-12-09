"""④ Matnni vektorga aylantirish (dense embedding).

`Embedder` protokoli orqali model almashtiriladigan qilingan: UTE-1, bge-m3,
multilingual-e5 — barchasi bitta interfeys orqasida. Testlarda soxta embedder
ishlatiladi, shunda testlar og'ir modelni yuklamaydi.
"""

from typing import Protocol

import numpy as np


class Embedder(Protocol):
    @property
    def dimension(self) -> int: ...

    def embed_queries(self, texts: list[str]) -> np.ndarray:
        """So'rovlar uchun L2-normallangan vektorlar, shakl: (n, dimension)."""
        ...

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        """Hujjat parchalari uchun L2-normallangan vektorlar."""
        ...


class SentenceTransformerEmbedder:
    """sentence-transformers asosidagi implementatsiya (query/passage prefikslari bilan)."""

    def __init__(self, model_name: str, cache_dir: str | None = None) -> None:
        raise NotImplementedError
