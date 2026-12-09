from engine.text import clean_page_text, strip_boilerplate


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


def test_clean_restores_legacy_cyrillic_glyphs_and_pua_bullets():
    assert clean_page_text("\uf0b7 тайѐрланган ѐзма иш") == "• тайёрланган ёзма иш"
