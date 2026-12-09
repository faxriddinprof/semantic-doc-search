"""Yuklash: faylni tekshirish, sha256 bo'yicha takrorni aniqlash, saqlash,
indekslash vazifasini navbatga qo'yish."""

import hashlib
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from django.db import transaction

from apps.documents.models import Document
from engine.ingestion import PdfError, count_pages

PDF_MAGIC = b"%PDF-"


def document_create(*, uploaded_file: UploadedFile) -> Document:
    """Faylni tekshirib saqlaydi va indekslashni navbatga qo'yadi.

    Xatolar (`ValidationError`) foydalanuvchiga ko'rsatiladigan o'zbekcha matnda.
    Indekslash tranzaksiya commit bo'lgandan KEYIN navbatga qo'yiladi — worker
    hali yozilmagan yozuvni qidirib qolmasligi uchun.
    """
    name = Path(uploaded_file.name or "hujjat.pdf").name
    _validate(uploaded_file, name)

    sha256 = _sha256(uploaded_file)
    existing = Document.objects.filter(sha256=sha256).first()
    if existing:
        raise ValidationError(f"«{name}» allaqachon yuklangan («{existing.title}» nomi bilan).")

    document = Document(title=Path(name).stem[:255], sha256=sha256, size_bytes=uploaded_file.size)
    document.file.save(name, uploaded_file, save=False)
    try:
        document.page_count = count_pages(Path(document.file.path))
    except PdfError as exc:
        document.file.delete(save=False)
        raise ValidationError(
            f"«{name}» ochilmadi: buzilgan yoki parol bilan himoyalangan."
        ) from exc
    if document.page_count == 0:
        document.file.delete(save=False)
        raise ValidationError(f"«{name}» da sahifa yo'q.")

    with transaction.atomic():
        document.save()
        transaction.on_commit(lambda: _enqueue_indexing(document.pk))
    return document


def _validate(uploaded_file: UploadedFile, name: str) -> None:
    if not name.lower().endswith(".pdf"):
        raise ValidationError(f"«{name}»: faqat PDF fayllar qabul qilinadi.")
    limit_mb = settings.MAX_UPLOAD_SIZE_MB
    if uploaded_file.size > limit_mb * 1024 * 1024:
        raise ValidationError(f"«{name}»: fayl hajmi {limit_mb} MB dan oshmasligi kerak.")
    uploaded_file.seek(0)
    head = uploaded_file.read(len(PDF_MAGIC))
    uploaded_file.seek(0)
    if head != PDF_MAGIC:
        raise ValidationError(f"«{name}»: fayl PDF emas (kengaytmasi .pdf bo'lsa ham).")


def _sha256(uploaded_file: UploadedFile) -> str:
    digest = hashlib.sha256()
    for part in uploaded_file.chunks():
        digest.update(part)
    uploaded_file.seek(0)
    return digest.hexdigest()


def _enqueue_indexing(document_id: int) -> None:
    from apps.documents.tasks import index_document  # sikl importdan qochish

    index_document.enqueue(document_id=document_id)
