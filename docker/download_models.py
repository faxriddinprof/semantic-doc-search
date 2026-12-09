"""Modellarni Docker build paytida obrazga yuklash (Django'siz — faqat engine).

Alohida skript: Docker qatlami faqat src/engine'ga bog'liq bo'ladi, ilova kodi
o'zgarganda ~4.5 GB modellar qayta yuklanmaydi. Model nomlari settings'dagi
standart qiymatlar bilan bir xil (EMBEDDING_MODEL / RERANKER_MODEL env).
"""

import os

from engine.ranking import CrossEncoderReranker
from engine.retrieval import SentenceTransformerEmbedder

cache_dir = os.environ["MODELS_DIR"]
embedder = SentenceTransformerEmbedder(
    os.environ.get("EMBEDDING_MODEL", "Metric-AI/UTE-1"), device="cpu", cache_dir=cache_dir
)
print("embedding:", embedder.model_name, embedder.dimension)
reranker = CrossEncoderReranker(
    os.environ.get("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3"), device="cpu", cache_dir=cache_dir
)
print("reranker:", reranker.model_name, reranker.score("salom", ["salom dunyo"]))
