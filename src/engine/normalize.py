"""② O'zbek tiliga xos matn normalizatsiyasi.

Ikki xil vazifa bor va ular ataylab ajratilgan:

* `clean_page_text`  — PDF artefaktlarini tozalaydi. Natija foydalanuvchiga
  KO'RSATILADI, shuning uchun registr va yozuv (kirill/lotin) o'zgartirilmaydi;
  faqat noto'g'ri kodlangan belgilar asl harfiga qaytariladi.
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
    "ѐ": "yo", "і": "i",
}  # fmt: skip
_CYRILLIC_RE = re.compile(r"[Ѐ-ӿ]")
_LATIN_RE = re.compile(r"[A-Za-z]")

# --- PDF shrift/OCR artefaktlari (haqiqiy hujjatlarda topilgan) ----------------
# Eski o'zbek kirill shriftlari ё o'rniga ѐ (U+0450) ishlatadi
_GLYPH_TABLE = str.maketrans({"ѐ": "ё", "Ѐ": "Ё"})
# Private Use Area — shriftga xos ro'yxat belgilari ( va h.k.)
_PUA_RE = re.compile(r"[-]")

# Gomogliflar: ko'rinishi bir xil, lekin boshqa alifbodagi harflar. OCR va ba'zi
# shriftlar lotin so'z ichiga kirill harfini (yoki aksincha) qo'yib yuboradi:
# "Ьuпdа" = "bunda", "Fуломов" = "Ғуломов".
_CYR_TO_LAT_HOMOGLYPHS = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k",
    "п": "n", "г": "r", "і": "i", "ј": "j", "ѕ": "s", "Ь": "b", "ь": "b",
    "ҳ": "h", "Ҳ": "H", "ў": "o'", "Ў": "O'", "Ы": "bl",  # lotin matnda kirill klaviaturasidan
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P",
    "С": "C", "Т": "T", "Х": "X", "У": "Y", "І": "I", "Ј": "J", "Ѕ": "S",
})  # fmt: skip
_LAT_TO_CYR_HOMOGLYPHS = str.maketrans({
    "a": "а", "c": "с", "e": "е", "o": "о", "p": "р", "x": "х", "y": "у",
    "A": "А", "B": "В", "C": "С", "E": "Е", "H": "Н", "K": "К", "M": "М", "O": "О",
    "P": "Р", "T": "Т", "X": "Х", "Y": "У", "F": "Ғ", "Q": "Қ", "q": "қ",
})  # fmt: skip
_WORD_RE = re.compile(r"[^\W\d_]+")

# OCR apostrofni nuqta deb o'qigan: "to.g.risidagi" -> "to'g'risidagi"
_OCR_APOSTROPHE_RE = re.compile(r"(?<=[a-z'])([og])\.(?=[a-z])|(?<![\w.])([og])\.(?=[a-z]{2})")

# Kamida 2 ta À-ÿ belgili so'z — cp1251 mojibake nomzodi (yakuniy qaror fix_mojibake'da)
_MOJIBAKE_RE = re.compile(r"\S*[\xc0-\xff]\S*[\xc0-\xff]\S*")

# Shrift ғ harfini Қ deb kodlagan holat: so'z ichidagi (kichik harfdan keyingi) Қ
_MIDWORD_QA_RE = re.compile(r"(?<=[а-яёўқҳ])Қ")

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
    text = fix_mixed_script(text)
    text = text.lower()
    text = cyrillic_to_latin(text)
    text = normalize_apostrophes(text)
    # Mosliklar tutashib ketadi ("to.g.ri": "o." almashgach "g." konteksti ko'rinmaydi),
    # shuning uchun o'zgarish to'xtaguncha takrorlanadi (amalda 1-2 marta)
    while (fixed := _OCR_APOSTROPHE_RE.sub(_ocr_apostrophe, text)) != text:
        text = fixed
    return " ".join(text.split())


def _ocr_apostrophe(match: re.Match[str]) -> str:
    return (match.group(1) or match.group(2)) + "'"


def _script_votes(text: str) -> tuple[int, int]:
    """(kirill, lotin) — faqat gomoglifi YO'Q harflar sanaladi.

    "Ьuпdа" da u, d — faqat lotinda bor; Ь, п, а esa ikkala alifboda ham bir xil
    ko'rinadi, shuning uchun alifboni aniqlashda ular "ovoz bermaydi".
    (maketrans kalitlari — belgi kodlari, shuning uchun ord())
    """
    cyr = sum(ord(ch) not in _CYR_TO_LAT_HOMOGLYPHS for ch in _CYRILLIC_RE.findall(text))
    lat = sum(ord(ch) not in _LAT_TO_CYR_HOMOGLYPHS for ch in _LATIN_RE.findall(text))
    return cyr, lat


def fix_mixed_script(text: str) -> str:
    """Lotin/kirill gomogliflarini asl alifbosiga qaytaradi.

    1) Aralash so'z ("Ьuпdа", "Fуломов"): alifbo so'zning o'zidagi gomoglifsiz harflar
       ovozi bilan aniqlanadi (teng bo'lsa — jami harflar, u ham teng bo'lsa — lotin).
    2) Faqat gomogliflardan iborat so'z ("3-ЬоЬ" = "3-bob"): so'zning o'zi hech narsa
       demaydi, shuning uchun MATN konteksti hal qiladi — matn aniq bir alifboda
       bo'lsa (5 barobar ustunlik), so'z shu alifboga o'tkaziladi.
    """
    cyr_total, lat_total = _script_votes(text)
    if lat_total > 5 * cyr_total:
        context = "lat"
    elif cyr_total > 5 * lat_total:
        context = "cyr"
    else:
        context = None

    def repair(match: re.Match[str]) -> str:
        word = match.group()
        cyr = _CYRILLIC_RE.findall(word)
        lat = _LATIN_RE.findall(word)
        if cyr and lat:
            cyr_votes, lat_votes = _script_votes(word)
            if (cyr_votes, len(cyr)) > (lat_votes, len(lat)):
                return word.translate(_LAT_TO_CYR_HOMOGLYPHS)
            return word.translate(_CYR_TO_LAT_HOMOGLYPHS)
        if len(word) >= 2 and _script_votes(word) == (0, 0):
            if context == "lat" and cyr:
                return word.translate(_CYR_TO_LAT_HOMOGLYPHS)
            if context == "cyr" and lat:
                return word.translate(_LAT_TO_CYR_HOMOGLYPHS)
        return word

    return _WORD_RE.sub(repair, text)


def fix_mojibake(text: str) -> str:
    """Windows-1251 da saqlangan kirill matn Latin-1 deb o'qilgan holat:
    "Êåëèøèê âà" -> "Келишик ва". O'zbek lotin matnida À-ÿ oralig'idagi belgilar deyarli
    uchramaydi, shuning uchun so'z harflarining ko'pchiligi (va kamida 2 tasi) shu
    oraliqda bo'lsa — bu mojibake. "Café" kabi so'zlarga tegilmaydi."""

    def decode(match: re.Match[str]) -> str:
        word = match.group()
        suspicious = sum("\xc0" <= ch <= "\xff" for ch in word)
        letters = sum(ch.isalpha() for ch in word)
        if suspicious < 2 or suspicious * 2 <= letters:
            return word
        return "".join(
            bytes([ord(ch)]).decode("cp1251") if "\xc0" <= ch <= "\xff" else ch for ch in word
        )

    return _MOJIBAKE_RE.sub(decode, text)


def repair_font_substitutions(pages: Sequence[str]) -> list[str]:
    """Hujjat darajasidagi shrift xatolarini tuzatadi.

    Ba'zi eski kirill shriftlarda `ғ` harfi `Қ` kodiga tushib qolgan: "тўҚри" (= тўғри).
    Belgi: hujjatda birorta ham `ғ` yo'q, lekin so'z ichida (kichik harfdan keyin) `Қ`
    ko'p uchraydi — normal matnda so'z o'rtasida bosh harf bo'lmaydi. Faqat shu
    holatda so'z ichidagi `Қ` -> `ғ`. So'z boshidagi `Қ` noaniq (Қуйидаги / Ғоя),
    shuning uchun tegilmaydi.
    """
    joined = "".join(pages)
    if "ғ" in joined or "Ғ" in joined or len(_MIDWORD_QA_RE.findall(joined)) < 5:
        return list(pages)
    return [_MIDWORD_QA_RE.sub("ғ", page) for page in pages]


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
    text = unicodedata.normalize("NFC", text).replace(_SOFT_HYPHEN, "")
    text = text.translate(_GLYPH_TABLE)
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
