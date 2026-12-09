"""⑤ Kalit so'z bo'yicha qidiruv (BM25).

O'zbek tili agglyutinativ: bitta o'zakdan o'nlab shakl yasaladi
(hisob, hisoblash, hisobini, hisoblanadi). To'liq so'zlar bo'yicha BM25 bularni
har xil so'z deb biladi. Yechim — PREFIKS STEMMING: har so'zning dastlabki
`prefix_len` harfi olinadi. Turkiy tillar (turk tili) bo'yicha IR tadqiqotlarida
5 harfli prefiks lingvistik stemmerlar darajasida natija bergan (Can va boshq., 2008),
o'zbek tili morfologiyasi esa xuddi shu tipda. Uzunlik `evaluation/` da tekshiriladi.

Bu modul `normalize_text` dan o'tgan matnni kutadi (kichik harf, lotin, ASCII apostrof).
"""

import math
import re
from collections import Counter, defaultdict

import numpy as np

_TOKEN_RE = re.compile(r"[a-z0-9']+")

# Eng ko'p uchraydigan yordamchi so'zlar: ma'no tashimaydi, faqat shovqin
STOPWORDS = frozenset(
    """
    va bilan uchun bu u ular ham esa yoki lekin ammo biroq agar chunki shu ushbu
    bir har hamda deb kabi edi emas ekan bo'lib bo'ladi bo'lgan bo'yicha qilib
    qanday nima nimaga qaysi qachon qayerda kim ning da dan ga ni mi
    """.split()
)


def tokenize(text: str, prefix_len: int = 5) -> list[str]:
    tokens = []
    for word in _TOKEN_RE.findall(text):
        word = word.strip("'")
        if len(word) < 2 or word in STOPWORDS:
            continue
        stem = word.replace("'", "")  # o'/g' apostrofi prefiks uzunligini "yemasin"
        tokens.append(stem[:prefix_len] if prefix_len and not stem.isdigit() else stem)
    return tokens


def bm25_idf(n_docs: int, doc_freq: int) -> float:
    """BM25 IDF (Lucene varianti, doim musbat)."""
    return math.log(1 + (n_docs - doc_freq + 0.5) / (doc_freq + 0.5))


def bm25_scores(
    query_terms: set[str],
    documents: list[list[str]],
    *,
    doc_freq: dict[str, int],
    n_docs: int,
    avg_len: float,
    k1: float = 1.2,
    b: float = 0.75,
) -> np.ndarray:
    """Tashqi manbadan olingan statistika bilan BM25 (masalan, PostgreSQL'dan).

    `documents` — faqat ballanadigan parchalar tokenlari; N, df va o'rtacha uzunlik esa
    BUTUN korpus bo'yicha beriladi. Formula LexicalIndex bilan aynan bir xil.
    """
    idf = {t: bm25_idf(n_docs, doc_freq[t]) for t in query_terms if doc_freq.get(t)}
    scores = np.zeros(len(documents), dtype=np.float32)
    for row, tokens in enumerate(documents):
        counts = Counter(tokens)
        norm = k1 * (1 - b + b * len(tokens) / avg_len) if avg_len else len(tokens)
        for term, weight in idf.items():
            tf = counts.get(term, 0)
            if tf:
                scores[row] += weight * tf * (k1 + 1) / (tf + norm)
    return scores


class LexicalIndex:
    """Xotiradagi BM25 indeks. ~1000-5000 parcha uchun qurish millisekundlar oladi."""

    def __init__(
        self,
        documents: list[str],
        *,
        prefix_len: int = 5,
        k1: float = 1.2,
        b: float = 0.75,
    ) -> None:
        self.prefix_len = prefix_len
        self.k1, self.b = k1, b
        self.size = len(documents)

        postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
        lengths = np.zeros(self.size, dtype=np.float32)
        for idx, doc in enumerate(documents):
            counts = Counter(tokenize(doc, prefix_len))
            lengths[idx] = sum(counts.values())
            for term, tf in counts.items():
                postings[term].append((idx, tf))

        avg_len = float(lengths.mean()) if self.size else 0.0
        # Har parcha uchun BM25 uzunlik normallash maxraji oldindan hisoblanadi
        self._norm = k1 * (1 - b + b * lengths / avg_len) if avg_len else lengths
        self._postings = {
            term: (
                np.fromiter((i for i, _ in plist), dtype=np.int32, count=len(plist)),
                np.fromiter((tf for _, tf in plist), dtype=np.float32, count=len(plist)),
            )
            for term, plist in postings.items()
        }
        self._idf = {term: bm25_idf(self.size, len(plist)) for term, plist in postings.items()}

    def scores(self, query: str) -> np.ndarray:
        """Barcha parchalar uchun BM25 ball (0 — umuman mos so'z yo'q)."""
        scores = np.zeros(self.size, dtype=np.float32)
        for term in set(tokenize(query, self.prefix_len)):
            if term not in self._postings:
                continue
            ids, tf = self._postings[term]
            scores[ids] += self._idf[term] * tf * (self.k1 + 1) / (tf + self._norm[ids])
        return scores
