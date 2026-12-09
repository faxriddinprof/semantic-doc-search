"""① PDF'dan sahifama-sahifa matn chiqarish.

Asosiy yo'l: PyMuPDF (tez, modelsiz). Sahifada matn qatlami bo'lmasa
(skanerlangan sahifa) — Tesseract OCR (`uzb`, `uzb_cyrl`) zaxira yo'li.
"""

from collections.abc import Iterator
from pathlib import Path

from engine.types import PageText


def extract_pages(pdf_path: Path) -> Iterator[PageText]:
    """PDF sahifalarini ketma-ket qaytaradi (xotirani tejash uchun generator)."""
    raise NotImplementedError


def count_pages(pdf_path: Path) -> int:
    raise NotImplementedError
