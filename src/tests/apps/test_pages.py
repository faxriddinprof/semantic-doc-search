import pytest
from django.urls import reverse


@pytest.mark.django_db
@pytest.mark.parametrize("url_name", ["search:index", "documents:index"])
def test_pages_render(client, url_name):
    response = client.get(reverse(url_name))
    assert response.status_code == 200
