from engine.ingestion import chunk_pages, split_sentences
from engine.schemas import PageText


def words(n: int, word: str = "so'z") -> str:
    return " ".join([word] * n)


def test_split_sentences_respects_abbreviations_and_initials():
    text = "Qonun 1995 y. qabul qilingan. A. Navoiy asarlari va h.k. o'rganiladi! Tamom?"
    assert split_sentences(text) == [
        "Qonun 1995 y. qabul qilingan.",
        "A. Navoiy asarlari va h.k. o'rganiladi!",
        "Tamom?",
    ]


def test_split_sentences_treats_paragraphs_as_boundaries():
    assert split_sentences("Sarlavha\n\nMatn birinchi gap.") == ["Sarlavha", "Matn birinchi gap."]


def test_chunks_never_cross_page_boundaries():
    pages = [PageText(1, "Birinchi sahifa gapi."), PageText(2, "Ikkinchi sahifa gapi.")]
    chunks = chunk_pages(pages)
    assert [(c.page_number, c.chunk_index, c.text) for c in chunks] == [
        (1, 0, "Birinchi sahifa gapi."),
        (2, 0, "Ikkinchi sahifa gapi."),
    ]


def test_chunks_respect_max_words_with_sentence_overlap():
    sentences = [f"{words(40, f'g{i}')}." for i in range(6)]  # 6 ta gap x 40 so'z
    chunks = chunk_pages([PageText(1, " ".join(sentences))], max_words=100, overlap_sentences=1)

    assert all(len(c.text.split()) <= 100 for c in chunks)
    # Har keyingi parcha oldingisining oxirgi gapi bilan boshlanadi
    for prev, nxt in zip(chunks, chunks[1:], strict=False):
        assert nxt.text.startswith(prev.text.split(". ")[-1].rstrip("."))
    # Hech bir gap yo'qolmaydi
    joined = " ".join(c.text for c in chunks)
    assert all(s in joined for s in sentences)


def test_small_tail_is_merged_into_previous_chunk():
    text = f"{words(90, 'a')}. {words(5, 'b')}."
    chunks = chunk_pages([PageText(1, text)], max_words=90, min_words=25)
    assert len(chunks) == 1
    assert chunks[0].text.endswith("b b b b b.")


def test_tail_merge_without_overlap_keeps_all_sentences():
    # Overlap sig'magan holat: dum birlashtirilganda ham birorta gap yo'qolmasligi kerak
    text = f"{words(80, 'a')}. {words(60, 'c')}. {words(5, 'd')}."
    chunks = chunk_pages([PageText(1, text)], max_words=100, min_words=25)
    joined = " ".join(c.text for c in chunks)
    assert words(60, "c") in joined and "d d d d d." in joined


def test_overlong_sentence_is_split_by_words():
    chunks = chunk_pages([PageText(1, words(320))], max_words=150, overlap_sentences=0)
    assert [len(c.text.split()) for c in chunks] == [150, 170]  # 20 so'zli dum qo'shildi


def test_empty_pages_produce_no_chunks():
    assert chunk_pages([PageText(1, ""), PageText(2, "   ")]) == []


def test_chunk_has_normalized_text_for_search():
    chunks = chunk_pages([PageText(1, "Ish Haqi oʻz vaqtida toʻlanadi.")])
    assert chunks[0].text == "Ish Haqi oʻz vaqtida toʻlanadi."
    assert chunks[0].text_norm == "ish haqi o'z vaqtida to'lanadi."
