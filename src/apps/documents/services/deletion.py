"""O'chirish: hujjat, uning parchalari (CASCADE) va diskdagi fayl."""

from django.db import transaction

from apps.documents.models import Document


def document_delete(*, document: Document) -> None:
    """Yozuv o'chiriladi, fayl esa faqat commit'dan keyin — tranzaksiya bekor bo'lsa,
    yozuv faylsiz qolmasligi uchun. Ishlayotgan indekslash buni o'zi sezib to'xtaydi."""
    file = document.file
    with transaction.atomic():
        document.delete()
        if file:
            transaction.on_commit(lambda: file.storage.delete(file.name))
