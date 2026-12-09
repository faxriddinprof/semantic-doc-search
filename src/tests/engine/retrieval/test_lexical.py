import pytest

from engine.retrieval import LexicalIndex, tokenize


def test_prefix_stemming_unifies_agglutinative_forms():
    # hisob / hisoblash / hisobini / hisoblanadi -> bitta "hisob" tokeni
    assert set(tokenize("hisob hisoblash hisobini hisoblanadi")) == {"hisob"}


def test_apostrophes_do_not_consume_prefix_and_stopwords_are_dropped():
    assert tokenize("to'g'risida va bilan o'qituvchi") == ["togri", "oqitu"]


def test_numbers_are_kept_whole():
    assert tokenize("6710 schyot 2007") == ["6710", "schyo", "2007"]


def test_bm25_ranks_matching_documents_higher():
    index = LexicalIndex(
        [
            "ish haqi har oy hisoblanadi va to'lanadi",
            "ombordagi materiallar inventarizatsiya qilinadi",
            "ish haqini hisoblash tartibi",
        ]
    )
    scores = index.scores("ish haqi qanday hisoblanadi")
    assert scores[1] == 0
    assert scores[0] > 0 and scores[2] > 0


def test_bm25_rare_terms_weigh_more():
    index = LexicalIndex(["haqi umumiy", "haqi umumiy", "haqi amortizatsiya"])
    scores = index.scores("haqi amortizatsiya")
    assert scores[2] > scores[0] == pytest.approx(scores[1])
