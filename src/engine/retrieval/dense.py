"""④ Matnni vektorga aylantirish (dense embedding).

`Embedder` protokoli orqali model almashtiriladigan qilingan: UTE-1, bge-m3,
multilingual-e5 — barchasi bitta interfeys orqasida. Testlarda soxta embedder
ishlatiladi, shunda testlar og'ir modelni yuklamaydi.

Asimmetrik modellar so'rov va hujjatni turli prefiks bilan kodlaydi
(UTE-1: "query: " / "", e5: "query: " / "passage: "). Prefikslar model
konfiguratsiyasidan olinadi, e5 kabi konfiguratsiyasida yo'q modellar uchun
quyidagi jadvaldan qo'shiladi. Prefiks noto'g'ri bo'lsa, sifat sezilarli tushadi.
"""

import logging
from typing import Protocol

import numpy as np

logger = logging.getLogger(__name__)

# Konfiguratsiyasida prompt yozilmagan, lekin prefiks talab qiladigan modellar
_KNOWN_PROMPTS = {
    "intfloat/multilingual-e5": {"query": "query: ", "document": "passage: "},
}


class Embedder(Protocol):
    @property
    def dimension(self) -> int: ...

    def embed_queries(self, texts: list[str]) -> np.ndarray:
        """So'rovlar uchun L2-normallangan vektorlar, shakl: (n, dimension), float32."""
        ...

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        """Hujjat parchalari uchun L2-normallangan vektorlar, float32."""
        ...


class SentenceTransformerEmbedder:
    """sentence-transformers asosidagi implementatsiya."""

    def __init__(
        self,
        model_name: str,
        *,
        device: str | None = None,
        batch_size: int = 16,
        max_seq_length: int = 512,
        cache_dir: str | None = None,
    ) -> None:
        from sentence_transformers import SentenceTransformer  # og'ir import — kerak bo'lganda

        self.model_name = model_name
        self.batch_size = batch_size
        self._model = SentenceTransformer(model_name, device=device, cache_folder=cache_dir)
        # Parchalarimiz ~300-400 token; uzun kontekst (UTE-1 da 8192) faqat xotira va vaqt sarfi
        self._model.max_seq_length = min(
            self._model.max_seq_length or max_seq_length, max_seq_length
        )

        for prefix, prompts in _KNOWN_PROMPTS.items():
            if model_name.startswith(prefix) and not self._model.prompts:
                self._model.prompts = dict(prompts)
        logger.info(
            "Embedder yuklandi: %s (device=%s, dim=%s, prompts=%s)",
            model_name,
            self._model.device,
            self.dimension,
            self._model.prompts,
        )

    @property
    def dimension(self) -> int:
        return int(self._model.get_sentence_embedding_dimension())

    def embed_queries(self, texts: list[str]) -> np.ndarray:
        return self._encode(texts, self._model.encode_query)

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        return self._encode(texts, self._model.encode_document)

    def _encode(self, texts: list[str], encode) -> np.ndarray:
        vectors = encode(
            texts,
            batch_size=self.batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return np.asarray(vectors, dtype=np.float32)
