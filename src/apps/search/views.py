from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET

from apps.core.http import is_htmx
from apps.documents.models import Document
from apps.search import services

# Bosh sahifadagi namunaviy so'rovlar (docs/samples PDF'lari uchun, parafraza)
SUGGESTIONS = [
    "ish haqi qanday hisoblanadi",
    "kasal bo'lib ishga chiqmagan xodimga qancha to'lanadi",
    "davlat tili to'g'risidagi qonun qachon qabul qilingan",
    "o'quvchilar yozadigan insho turlari",
    "ўқувчиларнинг ёзма нутқини ўстириш",
]


@require_GET
def search_index(request: HttpRequest) -> HttpResponse:
    """GET ?q=... — natijalar. URL'da so'rov saqlanadi: natijani ulashish/yangilash mumkin.
    HTMX so'rovida faqat natijalar bo'lagi qaytadi."""
    query = request.GET.get("q", "").strip()
    document_ids = [int(x) for x in request.GET.getlist("doc") if x.isdigit()]
    response = services.search(query=query, document_ids=document_ids) if query else None

    ready = Document.objects.filter(status=Document.Status.READY).only("id", "title")
    context = {
        "query": query,
        "response": response,
        "ready_documents": ready,
        "selected_ids": document_ids,
        "pending_count": Document.objects.exclude(status=Document.Status.READY)
        .exclude(status=Document.Status.FAILED)
        .count(),
    }
    if not query:
        context["suggestions"] = SUGGESTIONS
    template = "search/index.html"
    if is_htmx(request):
        template += "#results"
    return render(request, template, context)
