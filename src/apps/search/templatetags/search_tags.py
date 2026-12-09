"""Natija parchasida so'rov so'zlarini ajratib ko'rsatish.

So'zlar xuddi BM25 kabi solishtiriladi (normalizatsiya + 5 harfli prefiks), shuning
uchun "hisoblanadi" so'rovi "hisobga", kirill "ҳисоб" esa lotin "hisob" bilan mos keladi.
Ma'no bo'yicha topilgan natijada bunday so'z bo'lmasligi mumkin — bu normal.
"""

import re

from django import template
from django.utils.html import escape
from django.utils.safestring import SafeString, mark_safe

from engine.retrieval import tokenize
from engine.text import normalize_text

register = template.Library()

_WORD_RE = re.compile(r"[^\W_][\w'ʻʼ’‘`-]*", re.UNICODE)


@register.filter
def highlight(text: str, query: str) -> SafeString:
    terms = set(tokenize(normalize_text(query or "")))
    if not terms:
        return escape(text)
    out, last = [], 0
    for match in _WORD_RE.finditer(text):
        word = match.group(0)
        tokens = tokenize(normalize_text(word))
        out.append(escape(text[last : match.start()]))
        if tokens and tokens[0] in terms:
            out.append(f"<mark>{escape(word)}</mark>")
        else:
            out.append(escape(word))
        last = match.end()
    out.append(escape(text[last:]))
    return mark_safe("".join(out))


@register.filter
def score_level(percent: float) -> str:
    """Foiz darajasi — rang uchun. Chegaralar baholashdan (docs/evaluation):
    to'g'ri javoblar asosan >=50%, mavzudan tashqari so'rovlar <=12%."""
    if percent >= 70:
        return "high"
    if percent >= 35:
        return "mid"
    return "low"
