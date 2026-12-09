import pytest

from engine.normalize import (
    clean_page_text,
    cyrillic_to_latin,
    normalize_text,
    strip_boilerplate,
)


@pytest.mark.parametrize(
    "variant",
    ["o'qish", "o‘qish", "oʻqish", "o’qish", "o`qish", "Oʻqish", "ўқиш", "ЎҚИШ"],
)
def test_all_spellings_normalize_to_same_form(variant):
    assert normalize_text(variant) == "o'qish"


@pytest.mark.parametrize(
    ("cyrillic", "latin"),
    [
        ("ер", "yer"),  # е so'z boshida -> ye
        ("келди", "keldi"),  # undoshdan keyin -> e
        ("оилаев", "oilayev"),  # unlidan keyin -> ye
        ("цех", "sex"),  # ц so'z boshida -> s
        ("милиция", "militsiya"),  # unlidan keyin -> ts
        ("акция", "aksiya"),  # undoshdan keyin -> s (rasmiy imlo)
        ("маъно", "ma'no"),
        ("ғалаба", "g'alaba"),
        ("ҳисоблаш", "hisoblash"),
        ("иш ҳақи", "ish haqi"),
        ("шахс", "shaxs"),
    ],
)
def test_cyrillic_to_latin(cyrillic, latin):
    assert cyrillic_to_latin(cyrillic) == latin


def test_latin_text_is_untouched():
    assert cyrillic_to_latin("ish haqi") == "ish haqi"


def test_query_and_document_meet_across_scripts():
    assert normalize_text("Иш ҳақи қандай ҳисобланади?") == normalize_text(
        "Ish haqi qanday hisoblanadi?"
    )


def test_clean_joins_hyphenated_line_breaks_and_lines():
    raw = "Ish haqi oylik hisob-\nlanadi va to'la-\nnadi.\n\nYangi paragraf\ndavomi."
    expected = "Ish haqi oylik hisoblanadi va to'lanadi.\n\nYangi paragraf davomi."
    assert clean_page_text(raw) == expected


def test_clean_removes_soft_hyphen_and_extra_spaces():
    assert clean_page_text("mehnat­kor   xodim\t bor") == "mehnatkor xodim bor"


def test_clean_keeps_original_script_and_case():
    assert clean_page_text("Ўзбекистон Республикаси") == "Ўзбекистон Республикаси"


ARTICLES = [17, 4, 52, 9, 31]  # mazmundagi raqamlar sahifa bilan bog'liq emas


def test_strip_boilerplate_removes_repeating_headers_and_page_numbers():
    bodies = [
        [f"{n}-modda. Mehnat shartnomasi.", "Mazmun davomi.", f"Xulosa {n * 7}."] for n in ARTICLES
    ]
    pages = [["MEHNAT KODEKSI", *body, f"- {i} -"] for i, body in enumerate(bodies, start=1)]
    assert strip_boilerplate(pages) == bodies


def test_strip_boilerplate_handles_titled_footers_with_offset_numbering():
    # Kitob raqamlash 5 dan boshlangan: "Mehnat huquqi | 5", "Mehnat huquqi | 6", ...
    tails = ["Shartnoma.", "Ta'til.", "Ish vaqti.", "Mukofot.", "Intizom."]
    bodies = [[f"{n}-modda matni.", tail] for n, tail in zip(ARTICLES, tails, strict=True)]
    pages = [[*body, f"Mehnat huquqi | {i + 5}"] for i, body in enumerate(bodies)]
    assert strip_boilerplate(pages) == bodies


def test_strip_boilerplate_keeps_content_lines_with_unrelated_numbers():
    pages = [[f"{n}-modda. Ish haqi har oy to'lanadi.", f"Jami {n * 3} kun."] for n in ARTICLES]
    assert strip_boilerplate(pages) == pages


def test_strip_boilerplate_keeps_unique_lines_on_short_documents():
    pages = [["Kirish", "Birinchi sahifa matni."], ["Xulosa", "Ikkinchi sahifa matni."]]
    assert strip_boilerplate(pages) == pages
