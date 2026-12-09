"""Alifbo jadvallari va belgilar to'plamlari — faqat MA'LUMOT, logika yo'q.

O'zbek tilining ikki yozuvi (lotin, kirill), apostrof variantlari va haqiqiy
PDF'larda uchragan gomogliflar shu yerda bir joyda saqlanadi. Jadval o'zgarsa —
faqat shu fayl o'zgaradi, algoritmlar (script.py, cleaning.py, normalize.py) emas.
"""

import re

# --- Apostroflar -------------------------------------------------------------
# o' / g' va tutuq belgisi amalda ko'p xil yoziladi: ' ` ´ ‘ ’ ʻ ʼ ʹ ′
# Indeksda barchasi oddiy ASCII apostrofga keltiriladi.
APOSTROPHES = "`´‘’‛ʻʼʹʽ′＇"
APOSTROPHE_TABLE = str.maketrans(dict.fromkeys(APOSTROPHES, "'"))

# --- Kirill -> lotin (1995-yilgi rasmiy alifbo qoidalari asosida) --------------
CYR_VOWELS = set("аеёиоуўэюяы")
CYR_TO_LAT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ё": "yo", "ж": "j",
    "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
    "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f",
    "х": "x", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "'", "ы": "i", "ь": "",
    "э": "e", "ю": "yu", "я": "ya", "ў": "o'", "қ": "q", "ғ": "g'", "ҳ": "h",
    "ѐ": "yo", "і": "i",
}  # fmt: skip
CYRILLIC_RE = re.compile(r"[Ѐ-ӿ]")
LATIN_RE = re.compile(r"[A-Za-z]")

# --- PDF shrift artefaktlari (haqiqiy hujjatlarda topilgan) -------------------
# Eski o'zbek kirill shriftlari ё o'rniga ѐ (U+0450) ishlatadi
LEGACY_GLYPH_TABLE = str.maketrans({"ѐ": "ё", "Ѐ": "Ё"})

# Gomogliflar: ko'rinishi bir xil, lekin boshqa alifbodagi harflar. OCR va ba'zi
# shriftlar lotin so'z ichiga kirill harfini (yoki aksincha) qo'yib yuboradi:
# "Ьuпdа" = "bunda", "Fуломов" = "Ғуломов".
CYR_TO_LAT_HOMOGLYPHS = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k",
    "п": "n", "г": "r", "і": "i", "ј": "j", "ѕ": "s", "Ь": "b", "ь": "b",
    "ҳ": "h", "Ҳ": "H", "ў": "o'", "Ў": "O'", "Ы": "bl",  # lotin matnda kirill klaviaturasidan
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P",
    "С": "C", "Т": "T", "Х": "X", "У": "Y", "І": "I", "Ј": "J", "Ѕ": "S",
})  # fmt: skip
LAT_TO_CYR_HOMOGLYPHS = str.maketrans({
    "a": "а", "c": "с", "e": "е", "o": "о", "p": "р", "x": "х", "y": "у",
    "A": "А", "B": "В", "C": "С", "E": "Е", "H": "Н", "K": "К", "M": "М", "O": "О",
    "P": "Р", "T": "Т", "X": "Х", "Y": "У", "F": "Ғ", "Q": "Қ", "q": "қ",
})  # fmt: skip

# Yumshoq defis (U+00AD): ko'rinmaydi, lekin so'zni ikkiga bo'ladi
SOFT_HYPHEN = "­"
