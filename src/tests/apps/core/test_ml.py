import threading
import time

from django.conf import settings
from django.test import override_settings

from apps.core import ml


def test_singleton_creates_instance_once_under_concurrency():
    calls = []

    @ml._singleton
    def factory():
        calls.append(1)
        time.sleep(0.05)  # og'ir model yuklanishini taqlid qiladi
        return object()

    results = []
    threads = [threading.Thread(target=lambda: results.append(factory())) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(calls) == 1
    assert all(r is results[0] for r in results)


def test_reranker_can_be_disabled_by_settings():
    ml.get_reranker.cache_clear()
    try:
        with override_settings(SEARCH_ENGINE={**settings.SEARCH_ENGINE, "RERANKER_ENABLED": False}):
            assert ml.get_reranker() is None
    finally:
        ml.get_reranker.cache_clear()


def test_nested_singletons_do_not_deadlock():
    """Regressiya: get_search_engine() ichida get_embedder() chaqirilardi va umumiy
    qulf tufayli birinchi qidiruv so'rovi abadiy osilib qolardi."""

    @ml._singleton
    def inner():
        return object()

    @ml._singleton
    def outer():
        return inner()

    result = []
    thread = threading.Thread(target=lambda: result.append(outer()), daemon=True)
    thread.start()
    thread.join(timeout=2)
    assert result and result[0] is inner()
