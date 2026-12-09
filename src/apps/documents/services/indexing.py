"""Indekslash: PDF -> sahifalar -> parchalar -> vektorlar. Worker ichida bajariladi.

Progress `Document.processed_pages` orqali UI'ga ko'rinadi. Ikki bosqich bor:
matn ajratish (OCR bo'lsa sekin) va vektorlash (doim sekin), shuning uchun progress
"sahifa birligi"da hisoblanadi: ajratish 0..30%, vektorlash 30..100%.
"""

import logging
from pathlib import Path

import numpy as np
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.core import ml
from apps.documents.models import Chunk, Document
from engine.ingestion import OcrConfig, chunk_pages, extract_pages
from engine.retrieval import tokenize

logger = logging.getLogger(__name__)

EXTRACT_SHARE = 0.3
EMBED_BATCH = 16


class _Deleted(Exception):
    """Hujjat indekslash davomida o'chirildi — jimgina to'xtaymiz."""


def document_index(*, document_id: int) -> None:
    updated = Document.objects.filter(pk=document_id).update(
        status=Document.Status.PROCESSING, processed_pages=0, error_message=""
    )
    if not updated:
        logger.info("Hujjat %s topilmadi (o'chirilgan)", document_id)
        return
    document = Document.objects.get(pk=document_id)

    try:
        _index(document)
    except _Deleted:
        logger.info("Hujjat %s indekslash vaqtida o'chirildi", document_id)
    except Exception as exc:
        logger.exception("Hujjat %s indekslanmadi", document_id)
        Document.objects.filter(pk=document_id).update(
            status=Document.Status.FAILED, error_message=_user_error(exc)
        )


def _index(document: Document) -> None:
    total = max(document.page_count, 1)

    def progress(fraction: float) -> None:
        pages = min(total, round(total * fraction))
        if not Document.objects.filter(pk=document.pk).update(processed_pages=pages):
            raise _Deleted

    ocr = OcrConfig(enabled=settings.OCR_ENABLED)
    pages = extract_pages(
        Path(document.file.path),
        ocr=ocr,
        on_page=lambda done, n: progress(EXTRACT_SHARE * done / max(n, 1)),
    )
    chunks = chunk_pages(pages)
    if not chunks:
        raise ValueError(
            "PDF'da matn topilmadi (skaner qilingan bo'lishi mumkin)."
            if not ocr.enabled
            else "PDF'da o'qiladigan matn topilmadi."
        )

    # Modelga normallangan matn beriladi (qidiruvda so'rov ham normallanadi — engine)
    embedder = ml.get_embedder()
    _check_dimension(embedder.dimension)
    vectors: list[np.ndarray] = []
    for start in range(0, len(chunks), EMBED_BATCH):
        batch = chunks[start : start + EMBED_BATCH]
        vectors.append(embedder.embed_documents([c.text_norm for c in batch]))
        done = min(start + EMBED_BATCH, len(chunks)) / len(chunks)
        progress(EXTRACT_SHARE + (1 - EXTRACT_SHARE) * done)
    embeddings = np.vstack(vectors).astype(np.float32)

    with transaction.atomic():
        if not Document.objects.filter(pk=document.pk).exists():
            raise _Deleted
        Chunk.objects.filter(document=document).delete()  # qayta indekslash uchun
        Chunk.objects.bulk_create(
            [
                Chunk(
                    document=document,
                    page_number=c.page_number,
                    chunk_index=c.chunk_index,
                    text=c.text,
                    text_norm=c.text_norm,
                    lexical_text=" ".join(tokens := tokenize(c.text_norm)),
                    lexical_length=len(tokens),
                    embedding=vec,
                )
                for c, vec in zip(chunks, embeddings, strict=True)
            ],
            batch_size=500,
        )
        Document.objects.filter(pk=document.pk).update(
            status=Document.Status.READY,
            processed_pages=document.page_count,
            indexed_at=timezone.now(),
        )
    logger.info("Hujjat %s: %d sahifa, %d parcha", document.pk, len(pages), len(chunks))


def _check_dimension(model_dim: int) -> None:
    column_dim = Chunk._meta.get_field("embedding").dimensions
    if model_dim != column_dim:
        raise ValueError(
            f"Embedding modeli {model_dim} o'lchamli vektor beradi, bazadagi ustun esa "
            f"{column_dim} o'lchamli. SEARCH_ENGINE['EMBEDDING_DIM'] va migratsiyani moslang."
        )


def _user_error(exc: Exception) -> str:
    if isinstance(exc, ValueError):
        return str(exc)
    return f"Indekslashda kutilmagan xato: {exc.__class__.__name__}"
