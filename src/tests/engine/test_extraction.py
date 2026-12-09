import pytest

from engine.extraction import OcrConfig, PdfError, count_pages, extract_pages


def test_extracts_text_per_page_with_page_numbers(make_pdf):
    path = make_pdf(["Birinchi sahifa matni.", "Ikkinchi sahifa matni."])
    pages = extract_pages(path, ocr=OcrConfig(enabled=False))

    assert [p.page_number for p in pages] == [1, 2]
    assert "Birinchi sahifa matni." in pages[0].text
    assert "Ikkinchi sahifa matni." in pages[1].text


def test_removes_running_headers_and_page_numbers(make_pdf):
    chapters = [3, 11, 7, 20, 14]
    bodies = [
        f"{n}-bob. Mehnat munosabatlari.\nUshbu bobda {n * 3} ta modda bor." for n in chapters
    ]
    path = make_pdf(bodies, header="MEHNAT KODEKSI")
    pages = extract_pages(path, ocr=OcrConfig(enabled=False))

    for n, page in zip(chapters, pages, strict=True):
        assert page.text == f"{n}-bob. Mehnat munosabatlari. Ushbu bobda {n * 3} ta modda bor."


def test_joins_words_hyphenated_across_lines(make_pdf):
    path = make_pdf(["Ish haqi har oy hisob-\nlanadi va to'lanadi."])
    pages = extract_pages(path, ocr=OcrConfig(enabled=False))
    assert "hisoblanadi" in pages[0].text


def test_blank_page_keeps_numbering(make_pdf):
    path = make_pdf(["Matn bor.", "", "Yana matn."])
    pages = extract_pages(path, ocr=OcrConfig(enabled=False))
    assert [p.page_number for p in pages] == [1, 2, 3]
    assert pages[1].text == ""


def test_reports_progress(make_pdf):
    path = make_pdf(["a", "b", "c"])
    calls = []
    extract_pages(path, ocr=OcrConfig(enabled=False), on_page=lambda d, t: calls.append((d, t)))
    assert calls == [(1, 3), (2, 3), (3, 3)]


def test_count_pages(make_pdf):
    assert count_pages(make_pdf(["a", "b"])) == 2


def test_broken_file_raises_pdf_error(tmp_path):
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(b"bu pdf emas")
    with pytest.raises(PdfError):
        extract_pages(bad)
