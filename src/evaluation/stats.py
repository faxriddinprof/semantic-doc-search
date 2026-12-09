"""Baholash natijalarining statistik tahlili (results.json asosida).

Kichik namuna (n=22) uchun nuqtaviy baho yetarli emas, shuning uchun:
  * Hit@k — Wilson 95% ishonch oralig'i (binomial ulush, n kichik bo'lganda to'g'ri ishlaydi);
  * MRR — percentile bootstrap 95% CI (10 000 qayta tanlash);
  * konfiguratsiyalarni solishtirish — JUFTLANGAN tahlil (bir xil so'rovlar):
    MRR farqi uchun paired bootstrap CI, Hit@1 uchun aniq McNemar testi.

    cd src && uv run python -m evaluation.stats
"""

import json
import math
from pathlib import Path

import numpy as np

RESULTS = Path(__file__).resolve().parents[2] / "docs/evaluation/results.json"
RNG = np.random.default_rng(42)
B = 10_000


def wilson(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = successes / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def reciprocal_ranks(ranks: dict, ids: list[str], k: int = 10) -> np.ndarray:
    return np.array([1 / ranks[i] if ranks.get(i) and ranks[i] <= k else 0.0 for i in ids])


def bootstrap_ci(values: np.ndarray) -> tuple[float, float]:
    idx = RNG.integers(0, len(values), size=(B, len(values)))
    means = values[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def mcnemar_exact(a: np.ndarray, b: np.ndarray) -> tuple[int, int, float]:
    """a, b — bool (Hit@1). Faqat kelishmagan juftliklar hisobga olinadi."""
    only_a, only_b = int((a & ~b).sum()), int((~a & b).sum())
    n = only_a + only_b
    if n == 0:
        return only_a, only_b, 1.0
    tail = sum(math.comb(n, i) for i in range(0, min(only_a, only_b) + 1)) / 2**n
    return only_a, only_b, min(1.0, 2 * tail)


def main() -> None:
    data = json.loads(RESULTS.read_text())
    model = data["UTE-1 (norm)"]
    ids = sorted(model["hybrid+rerank"]["ranks"])
    n = len(ids)
    print(f"n = {n} so'rov\n")
    print("| Konfiguratsiya | Hit@1 (95% CI) | Hit@10 (95% CI) | MRR@10 (95% CI) |")
    print("|---|---|---|---|")
    for name in ["bm25", "dense", "hybrid", "dense+rerank", "hybrid+rerank"]:
        ranks = model[name]["ranks"]
        h1 = sum(1 for i in ids if ranks.get(i) == 1)
        h10 = sum(1 for i in ids if ranks.get(i) and ranks[i] <= 10)
        rr = reciprocal_ranks(ranks, ids)
        lo1, hi1 = wilson(h1, n)
        lo10, hi10 = wilson(h10, n)
        lo, hi = bootstrap_ci(rr)
        print(
            f"| {name} | {h1}/{n} = {h1 / n:.2f} [{lo1:.2f}, {hi1:.2f}] "
            f"| {h10}/{n} = {h10 / n:.2f} [{lo10:.2f}, {hi10:.2f}] "
            f"| {rr.mean():.3f} [{lo:.3f}, {hi:.3f}] |"
        )

    print("\nJuftlangan solishtirish: hybrid+rerank vs ...\n")
    print("| Bazaviy | ΔMRR (95% CI) | Hit@1: faqat bizda / faqat bazada | McNemar p |")
    print("|---|---|---|---|")
    ours = model["hybrid+rerank"]["ranks"]
    for name in ["bm25", "dense", "hybrid", "dense+rerank"]:
        base = model[name]["ranks"]
        diff = reciprocal_ranks(ours, ids) - reciprocal_ranks(base, ids)
        lo, hi = bootstrap_ci(diff)
        a = np.array([ours.get(i) == 1 for i in ids])
        b = np.array([base.get(i) == 1 for i in ids])
        only_a, only_b, p = mcnemar_exact(a, b)
        delta = f"{diff.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]"
        print(f"| {name} | {delta} | {only_a} / {only_b} | {p:.3f} |")


if __name__ == "__main__":
    main()
