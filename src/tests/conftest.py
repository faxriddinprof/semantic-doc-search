"""Umumiy pytest fixture'lari."""

from collections.abc import Callable
from pathlib import Path

import pymupdf
import pytest


@pytest.fixture
def make_pdf(tmp_path: Path) -> Callable[..., Path]:
    """Berilgan sahifa matnlaridan haqiqiy PDF yaratadi.

    Har sahifaga ixtiyoriy header (kolontitul) va pastki qismga sahifa raqami qo'yiladi —
    kolontitullarni tozalash logikasini haqiqiy PDF ustida tekshirish uchun.
    """

    def _make(pages: list[str], header: str | None = None, name: str = "test.pdf") -> Path:
        doc = pymupdf.open()
        for number, body in enumerate(pages, start=1):
            page = doc.new_page()
            y = 72
            if header:
                page.insert_text((72, 40), header, fontsize=9)
            for line in body.split("\n"):
                page.insert_text((72, y), line, fontsize=11)
                y += 16
            page.insert_text((300, 800), str(number), fontsize=9)
        path = tmp_path / name
        doc.save(path)
        doc.close()
        return path

    return _make
