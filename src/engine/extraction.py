"""① PDF'dan sahifama-sahifa matn chiqarish.

Asosiy yo'l — PyMuPDF: model talab qilmaydi, 100 sahifani soniyaning bir qismida o'qiydi
va matnni sahifa bo'yicha beradi (sahifa raqami natijaning majburiy qismi).

Zaxira yo'l — Tesseract OCR (`uzb+uzb_cyrl`): sahifada matn qatlami bo'lmasa
(skanerlangan sahifa), lekin rasm bo'lsa. Tesseract o'rnatilmagan bo'lsa, sahifa
bo'sh qoladi va bu log'da ogohlantiriladi — indekslash to'xtamaydi.

Ish tartibi ikki bosqichli: avval barcha sahifalarning xom satrlari olinadi, so'ng
butun hujjat statistikasi bo'yicha shrift xatolari tuzatiladi va takrorlanuvchi
kolontitullar aniqlanib, olib tashlanadi.
"""

import logging
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pymupdf

from engine.normalize import clean_page_text, repair_font_substitutions, strip_boilerplate
from engine.schemas import PageText

logger = logging.getLogger(__name__)

# Shundan kam belgili sahifa "matnsiz" hisoblanadi va OCR'ga nomzod bo'ladi
MIN_TEXT_CHARS = 25


@dataclass(frozen=True, slots=True)
class OcrConfig:
    enabled: bool = True
    languages: str = "uzb+uzb_cyrl+rus+eng"
    dpi: int = 300
    tessdata: str | None = None  # None -> TESSDATA_PREFIX yoki tizimdagi standart joy


class PdfError(Exception):
    """PDF ochilmadi yoki o'qib bo'lmadi (shifrlangan, buzilgan va h.k.)."""


def count_pages(pdf_path: Path) -> int:
    with _open(pdf_path) as doc:
        return doc.page_count


def extract_pages(
    pdf_path: Path,
    ocr: OcrConfig | None = None,
    on_page: Callable[[int, int], None] | None = None,
) -> list[PageText]:
    """PDF sahifalari matnini tozalangan holda qaytaradi.

    `on_page(bajarilgan, jami)` — progress uchun callback (UI'dagi foiz shu yerdan).
    Bo'sh sahifalar ham qaytariladi (matni ""), sahifa raqamlari uzilmasligi uchun.
    """
    ocr = ocr or OcrConfig()
    raw_pages: list[list[str]] = []
    ocr_flags: list[bool] = []

    with _open(pdf_path) as doc:
        total = doc.page_count
        for index, page in enumerate(doc):
            text, used_ocr = _page_text(page, ocr)
            raw_pages.append(text.splitlines())
            ocr_flags.append(used_ocr)
            if on_page:
                on_page(index + 1, total)

    # Hujjat darajasidagi tuzatishlar: butun hujjat statistikasi kerak
    fixed = repair_font_substitutions(["\n".join(lines) for lines in raw_pages])
    cleaned = strip_boilerplate([page.splitlines() for page in fixed])
    return [
        PageText(page_number=i + 1, text=clean_page_text("\n".join(lines)), is_ocr=used_ocr)
        for i, (lines, used_ocr) in enumerate(zip(cleaned, ocr_flags, strict=True))
    ]


def _open(pdf_path: Path) -> pymupdf.Document:
    try:
        doc = pymupdf.open(pdf_path)
    except Exception as exc:  # PyMuPDF turli xil xatolar tashlaydi
        raise PdfError(f"PDF faylni ochib bo'lmadi: {exc}") from exc
    if doc.needs_pass:
        doc.close()
        raise PdfError("PDF parol bilan himoyalangan")
    return doc


def _page_text(page: pymupdf.Page, ocr: OcrConfig) -> tuple[str, bool]:
    # sort=True — ko'p ustunli sahifalarda o'qish tartibini (yuqoridan pastga) tiklaydi
    text = page.get_text("text", sort=True)
    if len(text.strip()) >= MIN_TEXT_CHARS or not ocr.enabled or not page.get_images():
        return text, False

    try:
        textpage = page.get_textpage_ocr(
            language=ocr.languages,
            dpi=ocr.dpi,
            full=True,
            tessdata=ocr.tessdata or os.environ.get("TESSDATA_PREFIX"),
        )
        return page.get_text("text", textpage=textpage, sort=True), True
    except Exception as exc:  # Tesseract yo'q yoki til paketi topilmadi
        logger.warning("OCR bajarilmadi (sahifa %s): %s", page.number + 1, exc)
        return text, False
