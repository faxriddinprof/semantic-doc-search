"""Django integratsiya testlari uchun: og'ir modellar o'rniga soxta embedder,
vazifalar darhol (worker'siz), fayllar vaqtinchalik papkada."""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.core import ml
from apps.search.index import clear_search_index
from engine.search import SearchConfig, SearchEngine
from tests.fakes import FakeEmbedder

PAGES = [
    "Ish haqi xodimning mehnati uchun to'lanadigan pul mukofotidir. "
    "Ish haqi vaqtbay va ishbay shakllarda hisoblanadi. Vaqtbay shaklda ishlangan "
    "soatlar tarif stavkasiga ko'paytiriladi. Ishbay shaklda esa bajarilgan ish hajmi "
    "asos qilib olinadi va har bir birlik uchun belgilangan narx qo'llaniladi.",
    "Asosiy vositalarning eskirishi amortizatsiya deb ataladi. Amortizatsiya to'g'ri "
    "chiziqli usulda yoki kamayib boruvchi qoldiq usulida hisoblanadi. Bino va "
    "uskunalarning foydali xizmat muddati korxona tomonidan belgilanadi va hisob "
    "siyosatida aks ettiriladi. Tugatish qiymati ham hisobga olinadi.",
]


@pytest.fixture
def fake_ml(monkeypatch, settings, tmp_path):
    embedder = FakeEmbedder()
    engine = SearchEngine(embedder, None, SearchConfig(use_reranker=False))
    monkeypatch.setattr(ml, "get_embedder", lambda: embedder)
    monkeypatch.setattr(ml, "get_search_engine", lambda: engine)
    settings.TASKS = {"default": {"BACKEND": "django.tasks.backends.immediate.ImmediateBackend"}}
    settings.MEDIA_ROOT = tmp_path / "media"
    settings.OCR_ENABLED = False
    clear_search_index()
    yield
    clear_search_index()


@pytest.fixture
def pdf_upload(make_pdf):
    def _make(name="hisob.pdf", pages=None):
        path = make_pdf([_wrap(p) for p in (pages or PAGES)], name=name)
        return SimpleUploadedFile(name, path.read_bytes(), content_type="application/pdf")

    return _make


def _wrap(text: str, width: int = 80) -> str:
    """make_pdf qatorlarni o'zi bo'lmaydi — sahifadan chiqib ketmasligi uchun."""
    lines, line = [], ""
    for word in text.split():
        if len(line) + len(word) > width:
            lines.append(line)
            line = ""
        line = f"{line} {word}".strip()
    return "\n".join([*lines, line])
