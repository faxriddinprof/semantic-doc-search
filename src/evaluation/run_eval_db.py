"""Ilovaning o'zini (Django + PostgreSQL + pgvector) baholash.

run_eval.py modellarni xotiradagi korpusda solishtiradi; bu skript esa production
yo'lini — `apps.search.services.search` ni — xuddi shu so'rovlar bilan o'lchaydi.
Hujjatlar oldindan yuklangan va READY bo'lishi kerak (nomlari docs/samples dagidek).

    cd src && uv run python -m evaluation.run_eval_db
"""

import os
import statistics
import time
from pathlib import Path

import django
import yaml

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.search.services import search  # noqa: E402

QUERIES = Path(__file__).with_name("queries.yaml")


def main() -> None:
    spec = yaml.safe_load(QUERIES.read_text())
    ranks, latencies = {}, []
    search(query="isitish")  # modellarni yuklash (o'lchovga kirmaydi)
    for item in spec["queries"]:
        expected = item["expected"]
        title = Path(expected["document"]).stem
        started = time.perf_counter()
        results = search(query=item["query"]).results
        latencies.append((time.perf_counter() - started) * 1000)
        ranks[item["id"]] = next(
            (
                pos
                for pos, r in enumerate(results, start=1)
                if r.document_title == title and r.page_number in expected["pages"]
            ),
            None,
        )
    n = len(ranks)
    hit = lambda k: sum(1 for r in ranks.values() if r and r <= k) / n  # noqa: E731
    mrr = sum(1 / r for r in ranks.values() if r) / n
    negatives = [
        max((r.similarity_percent for r in search(query=q).results), default=0)
        for q in spec["negatives"]
    ]
    print(f"n={n}  Hit@1={hit(1):.2f}  Hit@3={hit(3):.2f}  Hit@10={hit(10):.2f}  MRR@10={mrr:.3f}")
    print(
        f"kechikish median={statistics.median(latencies):.0f} ms  salbiy max={max(negatives):.0f}%"
    )
    print("o'rinlar:", ranks)


if __name__ == "__main__":
    main()
