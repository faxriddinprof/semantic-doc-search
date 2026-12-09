"""O'zbek matni bilan ishlash (ML'siz, faqat qoidalar).

charsets   — alifbo jadvallari, gomogliflar (ma'lumot)
script     — yozuvni tiklash va o'girish: kirill -> lotin, gomoglif, mojibake
cleaning   — PDF artefaktlari (ko'rsatiladigan matn uchun)
normalize  — qidiruv ko'rinishi (indeks va so'rov uchun)
"""

from engine.text.cleaning import clean_page_text, strip_boilerplate
from engine.text.normalize import normalize_apostrophes, normalize_text
from engine.text.script import (
    cyrillic_to_latin,
    fix_mixed_script,
    fix_mojibake,
    repair_font_substitutions,
)

__all__ = [
    "clean_page_text",
    "cyrillic_to_latin",
    "fix_mixed_script",
    "fix_mojibake",
    "normalize_apostrophes",
    "normalize_text",
    "repair_font_substitutions",
    "strip_boilerplate",
]
