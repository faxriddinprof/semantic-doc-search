"""Yozuv (script) bilan ishlash: kirill -> lotin, gomogliflar, kodlash xatolari.

Bu modul matnni BUZILGAN ko'rinishidan ASL ko'rinishiga qaytaradi yoki bir
yozuvdan ikkinchisiga o'giradi. Ma'lumot jadvallari — charsets.py da.
"""

import re
from collections.abc import Sequence

from engine.text.charsets import (
    CYR_TO_LAT,
    CYR_TO_LAT_HOMOGLYPHS,
    CYR_VOWELS,
    CYRILLIC_RE,
    LAT_TO_CYR_HOMOGLYPHS,
    LATIN_RE,
)

_WORD_RE = re.compile(r"[^\W\d_]+")

# Kamida 2 ta À-ÿ belgili so'z — cp1251 mojibake nomzodi (yakuniy qaror fix_mojibake'da)
_MOJIBAKE_RE = re.compile(r"\S*[\xc0-\xff]\S*[\xc0-\xff]\S*")

# Shrift ғ harfini Қ deb kodlagan holat: so'z ichidagi (kichik harfdan keyingi) Қ
_MIDWORD_QA_RE = re.compile(r"(?<=[а-яёўқҳ])Қ")


def cyrillic_to_latin(text: str) -> str:
    """O'zbek kirill yozuvini lotinga o'giradi (kirish kichik harflarda kutiladi).

    Kontekstga bog'liq qoidalar:
      е -> "ye" so'z boshida, unli/ъ/ь dan keyin; aks holda "e"   (ер -> yer, келди -> keldi)
      ц -> "ts" unlidan keyin; aks holda "s"                       (цех -> sex, акция -> aktsiya)
    """
    if not CYRILLIC_RE.search(text):
        return text  # tez yo'l: lotin matnni o'zgartirmaymiz

    out: list[str] = []
    prev = ""
    for ch in text:
        if ch == "е":
            out.append("ye" if (not prev.isalpha() or prev in CYR_VOWELS or prev in "ъь") else "e")
        elif ch == "ц":
            out.append("ts" if prev in CYR_VOWELS else "s")
        else:
            out.append(CYR_TO_LAT.get(ch, ch))
        prev = ch
    return "".join(out)


def _script_votes(text: str) -> tuple[int, int]:
    """(kirill, lotin) — faqat gomoglifi YO'Q harflar sanaladi.

    "Ьuпdа" da u, d — faqat lotinda bor; Ь, п, а esa ikkala alifboda ham bir xil
    ko'rinadi, shuning uchun alifboni aniqlashda ular "ovoz bermaydi".
    (maketrans kalitlari — belgi kodlari, shuning uchun ord())
    """
    cyr = sum(ord(ch) not in CYR_TO_LAT_HOMOGLYPHS for ch in CYRILLIC_RE.findall(text))
    lat = sum(ord(ch) not in LAT_TO_CYR_HOMOGLYPHS for ch in LATIN_RE.findall(text))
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
        cyr = CYRILLIC_RE.findall(word)
        lat = LATIN_RE.findall(word)
        if cyr and lat:
            cyr_votes, lat_votes = _script_votes(word)
            if (cyr_votes, len(cyr)) > (lat_votes, len(lat)):
                return word.translate(LAT_TO_CYR_HOMOGLYPHS)
            return word.translate(CYR_TO_LAT_HOMOGLYPHS)
        if len(word) >= 2 and _script_votes(word) == (0, 0):
            if context == "lat" and cyr:
                return word.translate(CYR_TO_LAT_HOMOGLYPHS)
            if context == "cyr" and lat:
                return word.translate(LAT_TO_CYR_HOMOGLYPHS)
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
