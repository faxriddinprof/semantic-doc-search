"""Hujjatlar bo'yicha YOZISH amallari (biznes logika).

Viewlar faqat shu funksiyalarni chaqiradi; ORM bilan to'g'ridan-to'g'ri ishlamaydi.
"""

from django.core.files.uploadedfile import UploadedFile

from apps.documents.models import Document


def document_create(*, uploaded_file: UploadedFile) -> Document:
    """Faylni tekshiradi, sha256 bo'yicha takrorni aniqlaydi, saqlaydi va
    indekslash vazifasini navbatga qo'yadi."""
    raise NotImplementedError


def document_delete(*, document: Document) -> None:
    """Hujjatni, uning parchalarini va diskdagi faylni o'chiradi."""
    raise NotImplementedError


def document_index(*, document_id: int) -> None:
    """Indekslash pipeline'ini ishga tushiradi (worker ichida chaqiriladi)."""
    raise NotImplementedError
