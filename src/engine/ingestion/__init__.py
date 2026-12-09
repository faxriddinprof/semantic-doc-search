"""PDF -> sahifalar -> qidiruv parchalari.

pdf       — sahifama-sahifa matn (PyMuPDF), OCR zaxirasi (Tesseract)
chunking  — sahifa ichida, gap chegarasida, overlap bilan bo'laklash
"""

from engine.ingestion.chunking import chunk_pages, split_sentences
from engine.ingestion.pdf import OcrConfig, PdfError, count_pages, extract_pages

__all__ = [
    "OcrConfig",
    "PdfError",
    "chunk_pages",
    "count_pages",
    "extract_pages",
    "split_sentences",
]
