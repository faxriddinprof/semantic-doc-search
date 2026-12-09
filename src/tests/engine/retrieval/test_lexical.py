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


def test_bm25_scores_with_external_stats_match_lexical_index():
    """PostgreSQL yo'li (tashqi statistika) xotiradagi indeks bilan bir xil ball berishi kerak."""
    from collections import Counter

    import numpy as np

    from engine.retrieval import LexicalIndex, bm25_scores, tokenize

    docs = [
        "ish haqi vaqtbay shaklda hisoblanadi",
        "amortizatsiya to'g'ri chiziqli usulda hisoblanadi",
        "ish haqi ishbay shaklda bajarilgan ish hajmiga qarab",
        "kassa operatsiyalari hisobi",
    ]
    query = "ish haqi qanday hisoblanadi"
    tokens = [tokenize(d) for d in docs]
    df = Counter(t for doc in tokens for t in set(doc))

    expected = LexicalIndex(docs).scores(query)
    subset = [0, 2]  # faqat mos kelgan parchalar ballanadi, statistika esa butun korpusdan
    actual = bm25_scores(
        set(tokenize(query)),
        [tokens[i] for i in subset],
        doc_freq=dict(df),
        n_docs=len(docs),
        avg_len=sum(map(len, tokens)) / len(docs),
    )
    np.testing.assert_allclose(actual, expected[subset], rtol=1e-6)
