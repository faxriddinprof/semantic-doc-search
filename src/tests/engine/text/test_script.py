import pytest

from engine.text import (
    cyrillic_to_latin,
    fix_mixed_script,
    fix_mojibake,
    repair_font_substitutions,
)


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
