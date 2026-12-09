"""Modellarni Docker build paytida obrazga yuklash.

Faqat sentence-transformers'ga bog'liq (ilova kodiga emas): Docker qatlami shu
fayl o'zgarmaguncha keshdan olinadi, kod o'zgarganda ~4.5 GB qayta yuklanmaydi.
Yuklash usuli engine'dagi bilan bir xil (cache_folder=MODELS_DIR).
"""

import os

from sentence_transformers import CrossEncoder, SentenceTransformer

cache = os.environ["MODELS_DIR"]
embedder = SentenceTransformer(
    os.environ.get("EMBEDDING_MODEL", "Metric-AI/UTE-1"), device="cpu", cache_folder=cache
)
print("embedding:", embedder.get_sentence_embedding_dimension())
reranker = CrossEncoder(
    os.environ.get("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3"), device="cpu", cache_folder=cache
)
print("reranker:", reranker.predict([("salom", "salom dunyo")]))
