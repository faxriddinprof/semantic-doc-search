"""Testlar uchun soxta modellar: og'ir ML modellarini yuklamasdan pipeline
mexanikasini tekshirish uchun. Engine testlari ham, Django testlari ham ishlatadi."""

import hashlib

import numpy as np

from engine.retrieval import tokenize

DIM = 1024  # Chunk.embedding ustuni o'lchami bilan bir xil


class FakeEmbedder:
    """Prefiks-tokenlar xeshidan "bag of words" vektor — ma'noni emas, so'zlarni ko'radi,
    lekin pipeline mexanikasini tekshirish uchun yetarli va deterministik."""

    dimension = DIM

    def _embed(self, texts):
        out = np.zeros((len(texts), DIM), dtype=np.float32)
        for row, text in enumerate(texts):
            for token in tokenize(text):
                out[row, int(hashlib.md5(token.encode()).hexdigest(), 16) % DIM] += 1
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)

    embed_queries = embed_documents = _embed


class FakeReranker:
    """Berilgan so'z parchada bo'lsa — yuqori logit."""

    def __init__(self, keyword):
        self.keyword = keyword
        self.calls = 0

    def score(self, query, passages):
        self.calls += 1
        return [4.0 if self.keyword in p else -4.0 for p in passages]
