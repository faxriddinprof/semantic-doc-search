"""Hujjatlar bo'yicha O'QISH amallari."""

from django.db.models import Count, QuerySet

from apps.documents.models import Document


def document_list() -> QuerySet[Document]:
    return Document.objects.annotate(chunk_count=Count("chunks"))


def documents_have_active_jobs() -> bool:
    """UI status so'rovlarini (polling) qachon to'xtatishni bilish uchun."""
    return Document.objects.filter(
        status__in=[Document.Status.PENDING, Document.Status.PROCESSING]
    ).exists()
