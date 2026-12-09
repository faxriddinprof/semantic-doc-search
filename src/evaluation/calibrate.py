"""Reranker foizini kalibrlash va nomzodlar sonini (rerank_k) tanlash.

1) Kalibrlash (Platt scaling). Reranker xom logitining sigmoid'i bizning ma'lumotlarda
   yomon kalibrlangan: to'g'ri javob 3% ko'rinishi, aloqasiz mavzu esa 37% olishi mumkin.
   Shuning uchun p(mos | logit) = sigmoid(a·logit + b) modeli baholash to'plamidagi
   (logit, mos/mos emas) juftliklarida log-loss bo'yicha o'rnatiladi. Bor-yo'g'i 2 parametr —
   22 so'rovli to'plamda ham haddan tashqari moslashish (overfitting) xavfi past.

2) rerank_k. Reranker eng qimmat bosqich (vaqt nomzodlar soniga chiziqli bog'liq).
   Har xil k uchun MRR va kechikish o'lchanadi, nomzodlar manbai: dense yoki hybrid.

Ishlatish (src/ ichidan):
    uv run python -m evaluation.calibrate --device cpu --report ../docs/evaluation/CALIBRATION.md
"""

import argparse
import logging
import statistics
import time
from pathlib import Path

import numpy as np
import yaml

from engine.embeddings import SentenceTransformerEmbedder
from engine.pipeline import Corpus, SearchConfig, SearchEngine
from engine.rerank import CrossEncoderReranker
from engine.scoring import sigmoid
from evaluation.run_eval import ROOT, embed_cached, load_chunks

logger = logging.getLogger("calibrate")


def fit_platt(logits: np.ndarray, labels: np.ndarray, iters: int = 200) -> tuple[float, float]:
    """Logistik regressiya (1 belgi): Nyuton usuli + backtracking.

    Oddiy Nyuton qadami ma'lumotlar deyarli ajraladigan bo'lsa "uchib ketadi"
    (birinchi urinishda a=7·10^7 chiqdi), shuning uchun log-loss kamaymaguncha
    qadam yarmiga qisqartiriladi va kichik L2 regulyarizatsiya qo'shiladi.
    """
    x = np.stack([logits, np.ones_like(logits)], axis=1)
    reg = 1e-3

    def loss(w: np.ndarray) -> float:
        z = x @ w
        return float(np.mean(np.logaddexp(0, z) - labels * z) + reg * w[0] ** 2)

    w = np.array([1.0, 0.0])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(x @ w)))
        grad = x.T @ (p - labels) / len(labels) + np.array([2 * reg * w[0], 0])
        hess = x.T @ (x * (p * (1 - p))[:, None]) / len(labels) + np.diag([2 * reg, 1e-9])
        step = np.linalg.solve(hess, grad)
        t, current = 1.0, loss(w)
        while loss(w - t * step) > current and t > 1e-6:
            t /= 2
        w = w - t * step
        if np.abs(t * step).max() < 1e-9:
            break
    return float(w[0]), float(w[1])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="Metric-AI/UTE-1")
    parser.add_argument("--reranker", default="BAAI/bge-reranker-v2-m3")
    parser.add_argument("--device", default=None)
    parser.add_argument("--ks", nargs="+", type=int, default=[5, 10, 15, 20, 30])
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")

    spec = yaml.safe_load((Path(__file__).with_name("queries.yaml")).read_text())
    chunks = load_chunks(ROOT / "docs" / "samples")
    models_dir = str(ROOT / "data" / "models")
    embedder = SentenceTransformerEmbedder(args.model, device=args.device, cache_dir=models_dir)
    reranker = CrossEncoderReranker(args.reranker, device=args.device, cache_dir=models_dir)
    texts = [c.text_norm for c in chunks]
    corpus = Corpus(
        ids=list(range(len(chunks))),
        texts=texts,
        texts_norm=texts,
        embeddings=embed_cached(embedder, texts, ROOT / "data" / "cache" / "eval"),
    )
    engine = SearchEngine(embedder, reranker)
    max_k = max(args.ks)
    cfg = SearchConfig(rerank_k=max_k, candidates_k=max(50, max_k))

    def relevant(idx: int, expected: dict) -> bool:
        return chunks[idx].document == expected["document"] and chunks[idx].page in set(
            expected["pages"]
        )

    pairs_logit: list[float] = []
    pairs_label: list[int] = []
    per_query = []  # (expected, {source: [(idx, logit)]})
    latency: dict[int, list[float]] = {k: [] for k in args.ks}
    for q in spec["queries"]:
        r = engine.retrieve(corpus, q["query"], config=cfg)
        sources = {"dense": r.dense_top[:max_k], "hybrid": r.candidates[:max_k]}
        union = sorted(set(sources["dense"]) | set(sources["hybrid"]))
        logits = dict(
            zip(union, reranker.score(r.query_model, [texts[i] for i in union]), strict=True)
        )
        per_query.append(
            (q["expected"], {s: [(i, logits[i]) for i in v] for s, v in sources.items()})
        )
        for i in sources["hybrid"]:
            pairs_logit.append(logits[i])
            pairs_label.append(int(relevant(i, q["expected"])))
        for k in args.ks:  # kechikish: aynan k ta parchani qayta tartiblash vaqti
            t0 = time.perf_counter()
            reranker.score(r.query_model, [texts[i] for i in sources["hybrid"][:k]])
            latency[k].append((time.perf_counter() - t0) * 1000)

    negative_logits = []
    for negative in spec.get("negatives", []):
        r = engine.retrieve(corpus, negative, config=cfg)
        scores = reranker.score(r.query_model, [texts[i] for i in r.candidates[:max_k]])
        negative_logits.append(max(scores))
        pairs_logit += scores
        pairs_label += [0] * len(scores)

    a, b = fit_platt(np.array(pairs_logit), np.array(pairs_label, dtype=float))
    logger.info("Platt: a=%.4f b=%.4f", a, b)

    # --- rerank_k va nomzodlar manbai bo'yicha MRR ---------------------------------
    rows = []
    for source in ("dense", "hybrid"):
        for k in args.ks:
            rr, hit1 = [], []
            for expected, cand in per_query:
                ranked = sorted(cand[source][:k], key=lambda t: t[1], reverse=True)[:10]
                rank = next(
                    (n for n, (i, _) in enumerate(ranked, 1) if relevant(i, expected)), None
                )
                rr.append(1 / rank if rank else 0)
                hit1.append(rank == 1)
            rows.append((source, k, statistics.mean(hit1), statistics.mean(rr)))

    # --- Kalibrlash natijasi: to'g'ri top-1 va salbiylar foizi -----------------------
    top1_raw, top1_cal = [], []
    for expected, cand in per_query:
        best_idx, best_logit = max(cand["hybrid"][:20], key=lambda t: t[1])
        if relevant(best_idx, expected):
            top1_raw.append(100 * sigmoid(best_logit))
            top1_cal.append(100 * sigmoid(a * best_logit + b))
    rel = np.array([lg for lg, lb in zip(pairs_logit, pairs_label, strict=True) if lb])
    irr = np.array([lg for lg, lb in zip(pairs_logit, pairs_label, strict=True) if not lb])

    lines = [
        "# Reranker kalibrlash va rerank_k tanlash",
        "",
        f"Embedding: `{args.model}`, reranker: `{args.reranker}`, qurilma: `{args.device}`.",
        "",
        "## Logitlar taqsimoti",
        "",
        "| | soni | median | 10-persentil | 90-persentil |",
        "|---|---|---|---|---|",
        f"| mos parchalar | {len(rel)} | {np.median(rel):.2f} | {np.percentile(rel, 10):.2f} "
        f"| {np.percentile(rel, 90):.2f} |",
        f"| mos emas | {len(irr)} | {np.median(irr):.2f} | {np.percentile(irr, 10):.2f} "
        f"| {np.percentile(irr, 90):.2f} |",
        "",
        f"## Platt scaling: `p = sigmoid({a:.3f} · logit + {b:.3f})`",
        "",
        "| | xom sigmoid | kalibrlangan |",
        "|---|---|---|",
        f"| to'g'ri top-1 natija foizi (median) | {statistics.median(top1_raw):.1f}% "
        f"| {statistics.median(top1_cal):.1f}% |",
        f"| to'g'ri top-1 natija foizi (min) | {min(top1_raw):.1f}% | {min(top1_cal):.1f}% |",
        f"| salbiy so'rovlar max foizi | {100 * sigmoid(max(negative_logits)):.1f}% "
        f"| {100 * sigmoid(a * max(negative_logits) + b):.1f}% |",
        "",
        "## rerank_k: sifat va tezlik",
        "",
        "| Nomzodlar | k | Hit@1 | MRR@10 | Reranker vaqti (median) |",
        "|---|---|---|---|---|",
    ]
    for source, k, h1, mrr in rows:
        ms = statistics.median(latency[k]) if source == "hybrid" else float("nan")
        lines.append(f"| {source} | {k} | {h1:.2f} | {mrr:.3f} | {ms:.0f} ms |")
    report = "\n".join(lines)
    print(report)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report + "\n")


if __name__ == "__main__":
    main()
