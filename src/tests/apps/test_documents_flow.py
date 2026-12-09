"""To'liq oqim: yuklash -> indekslash (vazifa) -> qidiruv -> o'chirish."""

from pathlib import Path

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.documents import services
from apps.documents.models import Chunk, Document
from apps.search.services import search

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.usefixtures("fake_ml")]


def test_upload_indexes_document_and_makes_it_searchable(pdf_upload):
    document = services.document_create(uploaded_file=pdf_upload())
    document.refresh_from_db()

    assert document.status == Document.Status.READY
    assert document.page_count == 2
    assert document.progress_percent == 100
    assert Chunk.objects.filter(document=document).count() >= 2

    response = search(query="amortizatsiya usullari")
    assert response.results, "indekslangan hujjat qidiruvda topilishi kerak"
    top = response.results[0]
    assert (top.document_title, top.page_number) == ("hisob", 2)
    percents = [r.similarity_percent for r in response.results]
    assert percents == sorted(percents, reverse=True)
    assert all(0 <= p <= 100 for p in percents)


def test_duplicate_upload_is_rejected(pdf_upload):
    original = pdf_upload()
    content = original.read()
    original.seek(0)
    services.document_create(uploaded_file=original)
    copy = SimpleUploadedFile("nusxa.pdf", content)  # nomi boshqa, mazmuni bir xil
    with pytest.raises(ValidationError, match="allaqachon"):
        services.document_create(uploaded_file=copy)
    assert Document.objects.count() == 1


@pytest.mark.parametrize(
    ("name", "content", "error"),
    [
        ("rasm.png", b"%PDF-1.7", "faqat PDF"),
        ("soxta.pdf", b"bu pdf emas", "PDF emas"),
        ("buzuq.pdf", b"%PDF-1.7 buzilgan", "ochilmadi"),
    ],
)
def test_invalid_files_are_rejected(name, content, error):
    with pytest.raises(ValidationError, match=error):
        services.document_create(uploaded_file=SimpleUploadedFile(name, content))
    assert Document.objects.count() == 0


def test_delete_removes_file_chunks_and_search_results(pdf_upload):
    document = services.document_create(uploaded_file=pdf_upload())
    path = Path(document.file.path)
    assert search(query="ish haqi").results

    services.document_delete(document=Document.objects.get(pk=document.pk))

    assert not path.exists()
    assert Chunk.objects.count() == 0
    assert search(query="ish haqi").results == []


def test_search_can_be_limited_to_selected_documents(pdf_upload):
    first = services.document_create(uploaded_file=pdf_upload())
    second = services.document_create(
        uploaded_file=pdf_upload(name="boshqa.pdf", pages=["Ish haqi " + PAGES_EXTRA])
    )
    results = search(query="ish haqi", document_ids=[second.pk]).results
    assert results and {r.document_id for r in results} == {second.pk}
    assert first.pk not in {r.document_id for r in results}


PAGES_EXTRA = (
    "mehnat shartnomasida ko'rsatiladi. Xodim bilan ish beruvchi o'rtasidagi kelishuv "
    "yozma shaklda tuziladi va unda lavozim, ish vaqti hamda to'lov miqdori belgilanadi."
)


def test_upload_view_and_search_view(client, pdf_upload):
    response = client.post(
        reverse("documents:upload"), {"files": [pdf_upload()]}, headers={"HX-Request": "true"}
    )
    assert response.status_code == 200
    assert "Qidiruvga tayyor" in response.content.decode()
    assert "1 ta hujjat yuklandi" in response.content.decode()

    response = client.get(reverse("search:index"), {"q": "amortizatsiya"})
    html = response.content.decode()
    assert response.status_code == 200
    assert "2-sahifa" in html and "<mark>" in html

    document = Document.objects.get()
    response = client.get(reverse("documents:file", args=[document.pk]))
    assert response["Content-Type"] == "application/pdf"


def test_delete_view(client, pdf_upload):
    document = services.document_create(uploaded_file=pdf_upload())
    response = client.post(reverse("documents:delete", args=[document.pk]))
    assert response.status_code == 302
    assert not Document.objects.exists()
