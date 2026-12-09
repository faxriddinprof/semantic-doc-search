"""O'chirish: hujjat, uning parchalari (CASCADE) va diskdagi fayl."""

from apps.documents.models import Document


def document_delete(*, document: Document) -> None:
    raise NotImplementedError
