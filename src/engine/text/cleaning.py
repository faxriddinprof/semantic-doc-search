"""PDF artefaktlarini tozalash — natija foydalanuvchiga KO'RSATILADI.

Shuning uchun registr va yozuv (kirill/lotin) o'zgartirilmaydi; faqat PDF'dan
o'qishda paydo bo'lgan "axlat" olib tashlanadi va noto'g'ri kodlangan belgilar
asl harfiga qaytariladi.

* `clean_page_text`  — bitta sahifa: defislar, bo'shliqlar, paragraflar, belgilar.
* `strip_boilerplate` — butun hujjat: takrorlanuvchi header/footer, sahifa raqamlari.
"""

import re
import unicodedata
from collections import Counter
from collections.abc import Sequence

from engine.text.charsets import LEGACY_GLYPH_TABLE, SOFT_HYPHEN
from engine.text.script import fix_mixed_script, fix_mojibake

# Private Use Area — shriftga xos ro'yxat belgilari (\uf0b7 va h.k.)
_PUA_RE = re.compile(r"[-]")
_WS_RE = re.compile(r"[ \t  -​ 　]+")
_HYPHEN_BREAK_RE = re.compile(r"(\w)[-‐‑]\n\s*(\w)")
_PARAGRAPH_RE = re.compile(r"\n\s*\n")
_PAGE_NUMBER_RE = re.compile(r"^[\s\-–—]*\d{1,4}[\s\-–—]*$")


def clean_page_text(text: str) -> str:
    """PDF sahifa matnidan artefaktlarni olib tashlaydi, mazmunni o'zgartirmaydi.

    - yumshoq defis (U+00AD) o'chiriladi;
    - satr oxirida defis bilan bo'lingan so'z birlashtiriladi: "hisob-\\nlash" -> "hisoblash";
    - paragraf ichidagi satr o'tishlari bo'shliqqa aylanadi, paragraflar saqlanadi;
    - ortiqcha bo'shliqlar qisqartiriladi;
    - noto'g'ri kodlangan belgilar ASL harfga qaytariladi (ѐ -> ё, gomogliflar,
      shriftga xos PUA belgilar -> •). Ko'rinish o'zgarmaydi, lekin matn endi
      to'g'ri nusxalanadi va qidiriladi.
    """
    text = unicodedata.normalize("NFC", text).replace(SOFT_HYPHEN, "")
    text = text.translate(LEGACY_GLYPH_TABLE)
    text = _PUA_RE.sub("•", text)
    text = fix_mojibake(text)
    text = fix_mixed_script(text)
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
