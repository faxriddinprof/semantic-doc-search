from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def search_index(request: HttpRequest) -> HttpResponse:
    return render(request, "search/index.html")
