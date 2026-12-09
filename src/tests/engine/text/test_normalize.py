import pytest

from engine.text import normalize_text


@pytest.mark.parametrize(
    "variant",
    ["o'qish", "o‘qish", "oʻqish", "o’qish", "o`qish", "Oʻqish", "ўқиш", "ЎҚИШ"],
)
def test_all_spellings_normalize_to_same_form(variant):
    assert normalize_text(variant) == "o'qish"


def test_query_and_document_meet_across_scripts():
    assert normalize_text("Иш ҳақи қандай ҳисобланади?") == normalize_text(
        "Ish haqi qanday hisoblanadi?"
    )


def test_normalize_handles_legacy_yo_glyph():
    assert normalize_text("ѐзма") == "yozma"


@pytest.mark.parametrize(
    ("ocr", "expected"),
    [
        ("to.g.risidagi", "to'g'risidagi"),
        ("yig.indisi", "yig'indisi"),
        ("o.zbekiston", "o'zbekiston"),
        ("1.5 foiz", "1.5 foiz"),  # raqamlarga tegilmaydi
        ("va h.k. boshqalar", "va h.k. boshqalar"),
    ],
)
def test_normalize_repairs_ocr_apostrophes(ocr, expected):
    assert normalize_text(ocr) == expected
