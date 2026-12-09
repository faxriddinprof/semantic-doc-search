import pytest

from engine.normalize import (
    clean_page_text,
    cyrillic_to_latin,
    fix_mixed_script,
    fix_mojibake,
    normalize_text,
    repair_font_substitutions,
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


# --- Haqiqiy PDF'larda topilgan artefaktlar ------------------------------------


@pytest.mark.parametrize(
    ("broken", "fixed"),
    [
        ("Ьuпdа", "bunda"),  # OCR: lotin so'zda kirill gomogliflar (stat.uz)
        ("уогdаmidа", "yordamida"),
        ("buxgaltеriya", "buxgalteriya"),  # bitta kirill "е" (TSUE darsligi)
        ("Хaridorlar", "Xaridorlar"),
        ("Fуломов", "Ғуломов"),  # kirill so'zda lotin F = Ғ (Ziyonet)
        ("мaшқ", "машқ"),
        ("Ҳisobot", "Hisobot"),  # lotin matnda kirill Ҳ (TSUE)
        ("sўm", "so'm"),  # lotin matnda ў = o'
        ("hisoЫanadi", "hisoblanadi"),  # OCR: "bl" -> Ы
        ("Qодирий", "Қодирий"),
        ("ish haqi", "ish haqi"),  # toza so'zlarga tegilmaydi
        ("иш ҳақи", "иш ҳақи"),
    ],
)
def test_fix_mixed_script(broken, fixed):
    assert fix_mixed_script(broken) == fixed


def test_clean_restores_legacy_cyrillic_glyphs_and_pua_bullets():
    assert clean_page_text("\uf0b7 тайѐрланган ѐзма иш") == "• тайёрланган ёзма иш"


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


def test_repair_font_substitution_when_document_has_no_gh():
    # Shrift ғ ni Қ deb kodlagan: so'z ichidagi Қ -> ғ, so'z boshidagisi noaniq — tegilmaydi
    pages = ["тўҚри ва боҚлиқ", "машҚулот, луҚат, урҚу", "Қуйидаги тўҚрисида"]
    assert repair_font_substitutions(pages) == [
        "тўғри ва боғлиқ",
        "машғулот, луғат, урғу",
        "Қуйидаги тўғрисида",
    ]


def test_repair_font_substitution_skips_normal_documents():
    pages = ["тўғри", "машҚулот тўҚри боҚлиқ луҚат урҚу"]  # ғ bor -> shrift normal
    assert repair_font_substitutions(pages) == pages


def test_fix_mojibake_restores_cp1251_cyrillic():
    # Ziyonet hujjatidan haqiqiy satr (manbaning o'zida "кўнакчи" deb yozilgan)
    assert fix_mojibake("6. Êåëèøèê âà êўíàê÷è.") == "6. Келишик ва кўнакчи."
    assert fix_mojibake("Café va ish haqi") == "Café va ish haqi"  # 1 ta belgi — tegilmaydi


def test_homoglyph_only_word_follows_page_script():
    # "ЬоЬ" faqat gomogliflardan iborat — lotin matnda "bob"
    assert fix_mixed_script("3-ЬоЬ. Ish haqi medianasini hisoblash tartibi") == (
        "3-bob. Ish haqi medianasini hisoblash tartibi"
    )
    # Kirill matndagi lotin gomoglif so'z kirillga
    assert (
        fix_mixed_script("Мавзу: XX аср ўзбек адабиёти тарихи")
        == "Мавзу: ХХ аср ўзбек адабиёти тарихи"
    )


def test_homoglyph_only_word_untouched_without_clear_context():
    assert fix_mixed_script("ЬоЬ") == "ЬоЬ"
