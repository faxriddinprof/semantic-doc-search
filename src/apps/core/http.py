"""HTTP yordamchilari."""

from django.http import HttpRequest


def is_htmx(request: HttpRequest) -> bool:
    """So'rov HTMX'dan kelganmi (to'liq sahifa emas, faqat bo'lak kerak)."""
    return request.headers.get("HX-Request") == "true"
