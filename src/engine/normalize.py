"""② O'zbek tiliga xos matn normalizatsiyasi.

Ikki xil vazifa bor va ular ataylab ajratilgan:

* `clean_page_text`  — PDF artefaktlarini tozalaydi. Natija foydalanuvchiga
  KO'RSATILADI, shuning uchun harflar, registr va yozuv o'zgartirilmaydi.
* `normalize_text`   — qidiruv uchun yagona ko'rinish: kichik harf, kirill -> lotin,
  apostroflar bitta belgiga. Natija faqat indeks va so'rov uchun, ko'rsatilmaydi.

So'rov ham hujjat ham AYNAN bitta `normalize_text` dan o'tadi — aks holda ular
bir xil so'zni turlicha yozib qo'yadi va moslik yo'qoladi.
"""

import re
import unicodedata
from collections import Counter
from collections.abc import Sequence

# --- Apostroflar -------------------------------------------------------------
# o' / g' va tutuq belgisi amalda ko'p xil yoziladi: ' ` ´ ‘ ’ ʻ ʼ ʹ ′
# Indeksda barchasi oddiy ASCII apostrofga keltiriladi.
_APOSTROPHES = "`´‘’‛ʻʼʹʽ′＇"
_APOSTROPHE_TABLE = str.maketrans(dict.fromkeys(_APOSTROPHES, "'"))

# --- Kirill -> lotin (1995-yilgi rasmiy alifbo qoidalari asosida) --------------
_CYR_VOWELS = set("аеёиоуўэюяы")
_CYR_SIMPLE = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ё": "yo", "ж": "j",
    "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
    "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f",
    "х": "x", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "'", "ы": "i", "ь": "",
    "э": "e", "ю": "yu", "я": "ya", "ў": "o'", "қ": "q", "ғ": "g'", "ҳ": "h",
}  # fmt: skip
_CYRILLIC_RE = re.compile(r"[Ѐ-ӿ]")

_SOFT_HYPHEN = "­"
_WS_RE = re.compile(r"[ \t  -​ 　]+")
_HYPHEN_BREAK_RE = re.compile(r"(\w)[-‐‑]\n\s*(\w)")
_PARAGRAPH_RE = re.compile(r"\n\s*\n")
_PAGE_NUMBER_RE = re.compile(r"^[\s\-–—]*\d{1,4}[\s\-–—]*$")


def cyrillic_to_latin(text: str) -> str:
    """O'zbek kirill yozuvini lotinga o'giradi (kirish kichik harflarda kutiladi).

    Kontekstga bog'liq qoidalar:
      е -> "ye" so'z boshida, unli/ъ/ь dan keyin; aks holda "e"   (ер -> yer, келди -> keldi)
      ц -> "ts" unlidan keyin; aks holda "s"                       (цех -> sex, акция -> aktsiya)
    """
    if not _CYRILLIC_RE.search(text):
        return text  # tez yo'l: lotin matnni o'zgartirmaymiz

    out: list[str] = []
    prev = ""
    for ch in text:
        if ch == "е":
            out.append("ye" if (not prev.isalpha() or prev in _CYR_VOWELS or prev in "ъь") else "e")
        elif ch == "ц":
            out.append("ts" if prev in _CYR_VOWELS else "s")
        else:
            out.append(_CYR_SIMPLE.get(ch, ch))
        prev = ch
    return "".join(out)


def normalize_apostrophes(text: str) -> str:
    return text.translate(_APOSTROPHE_TABLE)


def normalize_text(text: str) -> str:
    """Qidiruv uchun yagona ko'rinish (indeks va so'rovga birdek qo'llanadi)."""
    text = unicodedata.normalize("NFKC", text).replace(_SOFT_HYPHEN, "")
    text = text.lower()
    text = cyrillic_to_latin(text)
    text = normalize_apostrophes(text)
    return " ".join(text.split())


def clean_page_text(text: str) -> str:
    """PDF sahifa matnidan artefaktlarni olib tashlaydi, mazmunni o'zgartirmaydi.

    - yumshoq defis (U+00AD) o'chiriladi;
    - satr oxirida defis bilan bo'lingan so'z birlashtiriladi: "hisob-\\nlash" -> "hisoblash";
    - paragraf ichidagi satr o'tishlari bo'shliqqa aylanadi, paragraflar saqlanadi;
    - ortiqcha bo'shliqlar qisqartiriladi.
    """
    text = unicodedata.normalize("NFC", text).replace(_SOFT_HYPHEN, "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _HYPHEN_BREAK_RE.sub(r"\1\2", text)

    paragraphs = []
    for para in _PARAGRAPH_RE.split(text):
        para = _WS_RE.sub(" ", para.replace("\n", " ")).strip()
        if para:
            paragraphs.append(para)
    return "\n\n".join(paragraphs)


def strip_boilerplate(
    pages: Sequence[list[str]],
    edge_lines: int = 2,
    min_share: float = 0.5,
) -> list[list[str]]:
    """Har sahifada takrorlanuvchi header/footer va sahifa raqamlarini olib tashlaydi.

    `pages` — har sahifa uchun satrlar ro'yxati. Sahifaning birinchi/oxirgi
    `edge_lines` satri ko'rib chiqiladi: agar satr (raqamlari olib tashlangan holda)
    sahifalarning kamida `min_share` qismida uchrasa — bu kolontitul.
    Hujjat 3 sahifadan kam bo'lsa, statistika ishonchsiz — faqat sahifa raqamlari o'chiriladi.
    """

    def keys(line: str, page_index: int) -> set[str]:
        """Satrning solishtirish kalitlari.

        Raqamsiz satr — o'zi (aynan takrorlanishi kerak, masalan "MEHNAT KODEKSI").
        Raqamli satr — har bir raqam uchun "niqoblangan satr + (raqam - sahifa indeksi)".
        Kolontitul raqami sahifa bilan birga o'sadi ("Kodeks 12" -> "Kodeks 13"), shuning uchun
        siljish doimiy bo'ladi; mazmundagi raqamlar ("3-modda", "2026-yil") bunday bo'lmaydi.
        """
        line = " ".join(line.split()).lower()
        numbers = re.findall(r"\d+", line)
        if not numbers:
            return {line}
        masked = re.sub(r"\d+", "#", line)
        return {f"{masked}|{int(n) - page_index}" for n in numbers}

    def edges(lines: list[str]) -> tuple[list[int], list[int]]:
        # Bo'sh satrlar hisobga olinmaydi: chet = birinchi/oxirgi N ta MATNLI satr
        filled = [i for i, line in enumerate(lines) if line.strip()]
        return filled[:edge_lines], filled[-edge_lines:]

    page_edges = [edges(lines) for lines in pages]

    # Tepa va past alohida sanaladi: header tepada, footer pastda takrorlanadi
    top_counts: Counter[str] = Counter()
    bottom_counts: Counter[str] = Counter()
    if len(pages) >= 3:
        for p, (lines, (top, bottom)) in enumerate(zip(pages, page_edges, strict=True)):
            top_counts.update(set().union(*(keys(lines[i], p) for i in top)))
            bottom_counts.update(set().union(*(keys(lines[i], p) for i in bottom)))
    threshold = max(3, int(len(pages) * min_share))

    def is_repeating(line: str, page_index: int, counts: Counter[str]) -> bool:
        return any(counts[k] >= threshold for k in keys(line, page_index))

    result = []
    for p, (lines, (top, bottom)) in enumerate(zip(pages, page_edges, strict=True)):
        drop = {i for i in top if is_repeating(lines[i], p, top_counts)}
        drop |= {i for i in bottom if is_repeating(lines[i], p, bottom_counts)}
        drop |= {i for i in set(top) | set(bottom) if _PAGE_NUMBER_RE.match(lines[i])}
        result.append([line for i, line in enumerate(lines) if i not in drop])
    return result
