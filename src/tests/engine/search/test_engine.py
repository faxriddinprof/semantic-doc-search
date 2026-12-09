import numpy as np
import pytest

from engine.search import Corpus, SearchConfig, SearchEngine
from tests.fakes import FakeEmbedder, FakeReranker

TEXTS = [
    "ish haqi har oy hisoblanadi va xodimga to'lanadi",
    "ombordagi materiallar inventarizatsiya qilinadi",
    "asosiy vositalar amortizatsiyasi hisoblash usullari",
    "ta'til haqi o'rtacha ish haqi asosida hisoblanadi",
]


@pytest.fixture
def engine_and_corpus():
    embedder = FakeEmbedder()
    corpus = Corpus(
        ids=[10, 11, 12, 13],
        texts=TEXTS,
        texts_norm=TEXTS,
        embeddings=embedder.embed_documents(TEXTS),
    )
    return SearchEngine(embedder), corpus


def test_results_are_sorted_and_percent_matches_order(engine_and_corpus):
    engine, corpus = engine_and_corpus
    results = engine.search(corpus, "Ish haqi qanday hisoblanadi?", config=SearchConfig(top_k=3))
    assert results[0].chunk_id in {10, 13}
    finals = [r.final_score for r in results]
    assert finals == sorted(finals, reverse=True)  # invariant: tartib = foiz
    assert all(0 <= f <= 100 for f in finals)


def test_cyrillic_query_finds_latin_text(engine_and_corpus):
    engine, corpus = engine_and_corpus
    results = engine.search(corpus, "инвентаризация")
    assert results[0].chunk_id == 11


def test_reranker_decides_final_order(engine_and_corpus):
    engine, corpus = engine_and_corpus
    engine.reranker = FakeReranker(keyword="amortizatsiya")
    results = engine.search(corpus, "ish haqi hisoblash")
    assert results[0].chunk_id == 12
    assert results[0].final_score > 95 and results[-1].final_score < 5


def test_reranker_can_be_disabled_by_config(engine_and_corpus):
    engine, corpus = engine_and_corpus
    engine.reranker = FakeReranker(keyword="amortizatsiya")
    engine.search(corpus, "ish haqi", config=SearchConfig(use_reranker=False))
    assert engine.reranker.calls == 0


def test_allowed_mask_filters_documents(engine_and_corpus):
    engine, corpus = engine_and_corpus
    allowed = np.array([False, True, True, False])
    results = engine.search(corpus, "ish haqi hisoblanadi", allowed=allowed)
    assert {r.chunk_id for r in results} <= {11, 12}


@pytest.mark.parametrize("query", ["", "   "])
def test_empty_query_returns_nothing(engine_and_corpus, query):
    engine, corpus = engine_and_corpus
    assert engine.search(corpus, query) == []


def test_corpus_validates_lengths():
    with pytest.raises(ValueError):
        Corpus(ids=[1], texts=["a", "b"], texts_norm=["a", "b"], embeddings=np.zeros((2, 4)))
