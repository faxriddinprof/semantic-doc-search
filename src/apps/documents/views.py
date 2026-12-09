"""Hujjatlar sahifasi: ro'yxat, yuklash, o'chirish, PDF'ni ochish.

HTMX so'rovlarida faqat ro'yxat bo'lagi (partial) qaytariladi; JS o'chiq bo'lsa
oddiy forma + redirect ishlaydi (progressive enhancement).
"""

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from apps.core.http import is_htmx
from apps.documents import selectors, services
from apps.documents.models import Document

MAX_FILES_PER_UPLOAD = 20


def _list_context() -> dict:
    return {
        "documents": selectors.document_list(),
        "polling": selectors.documents_have_active_jobs(),
        "max_upload_mb": settings.MAX_UPLOAD_SIZE_MB,
    }


def _respond(request: HttpRequest) -> HttpResponse:
    if is_htmx(request):
        return render(request, "documents/index.html#document_list", _list_context())
    return redirect("documents:index")


@require_GET
def document_index(request: HttpRequest) -> HttpResponse:
    template = "documents/index.html"
    if is_htmx(request) and request.GET.get("partial") == "list":
        template += "#document_list"
    return render(request, template, _list_context())


@require_POST
def document_upload(request: HttpRequest) -> HttpResponse:
    files = request.FILES.getlist("files")
    if not files:
        messages.error(request, "Fayl tanlanmagan.")
    elif len(files) > MAX_FILES_PER_UPLOAD:
        messages.error(request, f"Bir martada ko'pi bilan {MAX_FILES_PER_UPLOAD} ta fayl.")
    else:
        created = 0
        for uploaded in files:
            try:
                services.document_create(uploaded_file=uploaded)
                created += 1
            except ValidationError as exc:
                for message in exc.messages:
                    messages.error(request, message)
        if created:
            messages.success(request, f"{created} ta hujjat yuklandi, indekslash boshlandi.")
    return _respond(request)


@require_POST
def document_delete(request: HttpRequest, pk: int) -> HttpResponse:
    document = get_object_or_404(Document, pk=pk)
    title = document.title
    services.document_delete(document=document)
    messages.success(request, f"«{title}» o'chirildi.")
    return _respond(request)


@require_GET
def document_file(request: HttpRequest, pk: int) -> FileResponse:
    """PDF'ni brauzerda ochish (natijadan `#page=N` bilan kerakli sahifaga o'tiladi)."""
    document = get_object_or_404(Document, pk=pk)
    try:
        handle = document.file.open("rb")
    except FileNotFoundError as exc:
        raise Http404("Fayl topilmadi") from exc
    return FileResponse(
        handle, content_type="application/pdf", filename=document.file.name.rsplit("/", 1)[-1]
    )
