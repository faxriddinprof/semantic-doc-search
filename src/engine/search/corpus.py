"""Xotiradagi qidiruv indeksi: parchalar matni, vektorlar matritsasi va BM25.

Corpus — faqat MA'LUMOT (va undan quriladigan BM25 indeks). Modellarni bilmaydi:
vektorlarni kim hisoblagani (Django worker'i yoki baholash skripti) unga ahamiyatsiz.
"""

from dataclasses import dataclass, field

import numpy as np

from engine.retrieval.lexical import LexicalIndex


@dataclass
class Corpus:
    ids: list[int]  # tashqi identifikator (Django'da Chunk.pk)
    texts: list[str]  # model va reranker ko'radigan matn
    texts_norm: list[str]  # BM25 uchun
    embeddings: np.ndarray  # (n, dim), L2-normallangan float32
    # `texts` normalizatsiya qilinganmi? So'rov ham AYNAN shu ko'rinishda modelga beriladi
    model_text_normalized: bool = True
    prefix_len: int = 5
    lexical: LexicalIndex = field(init=False)

    def __post_init__(self) -> None:
        if len(self.ids) != len(self.texts) or len(self.ids) != len(self.embeddings):
            raise ValueError("Corpus maydonlari uzunligi mos emas")
        self.lexical = LexicalIndex(self.texts_norm, prefix_len=self.prefix_len)

    def __len__(self) -> int:
        return len(self.ids)
