"""② O'zbek tiliga xos matn normalizatsiyasi.

- o' / g' apostrof variantlarini (' ‘ ’ ʻ ʼ `) bitta shaklga keltirish;
- kirill -> lotin transliteratsiyasi (hujjatga ham, so'rovga ham);
- satr oxirida defis bilan bo'lingan so'zlarni birlashtirish;
- takrorlanuvchi header/footer va sahifa raqamlarini tozalash.
"""


def normalize_text(text: str) -> str:
    """Qidiruv uchun matnni yagona ko'rinishga keltiradi."""
    raise NotImplementedError


def cyrillic_to_latin(text: str) -> str:
    raise NotImplementedError


def clean_page_text(text: str) -> str:
    """PDF artefaktlarini tozalaydi (defis bilan bo'linish, ortiqcha bo'shliqlar)."""
    raise NotImplementedError
