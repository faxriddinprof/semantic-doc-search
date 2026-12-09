"""Yuklash: faylni tekshirish, sha256 bo'yicha takrorni aniqlash, saqlash,
indekslash vazifasini navbatga qo'yish."""

from django.core.files.uploadedfile import UploadedFile

from apps.documents.models import Document


def document_create(*, uploaded_file: UploadedFile) -> Document:
    raise NotImplementedError
