"""Qidiruv uchun yagona matn ko'rinishi — indeks va so'rovga BIRDEK qo'llanadi.

kichik harf, kirill -> lotin, apostroflar bitta belgiga, OCR xatolari tuzatilgan.
Natija foydalanuvchiga ko'rsatilmaydi (ko'rsatish uchun — cleaning.py).

So'rov ham, hujjat ham AYNAN shu `normalize_text` dan o'tadi — aks holda ular
bir xil so'zni turlicha yozib qo'yadi va moslik yo'qoladi.
"""

import re
import unicodedata

from engine.text.charsets import APOSTROPHE_TABLE, SOFT_HYPHEN
from engine.text.script import cyrillic_to_latin, fix_mixed_script

# OCR apostrofni nuqta deb o'qigan: "to.g.risidagi" -> "to'g'risidagi"
_OCR_APOSTROPHE_RE = re.compile(r"(?<=[a-z'])([og])\.(?=[a-z])|(?<![\w.])([og])\.(?=[a-z]{2})")


def normalize_apostrophes(text: str) -> str:
    return text.translate(APOSTROPHE_TABLE)


def normalize_text(text: str) -> str:
    """Qidiruv uchun yagona ko'rinish (indeks va so'rovga birdek qo'llanadi)."""
    text = unicodedata.normalize("NFKC", text).replace(SOFT_HYPHEN, "")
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
