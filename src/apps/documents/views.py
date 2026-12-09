from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from apps.documents import selectors


def document_index(request: HttpRequest) -> HttpResponse:
    return render(request, "documents/index.html", {"documents": selectors.document_list()})
