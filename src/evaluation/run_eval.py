"""Qidiruv sifatini haqiqiy PDF'larda o'lchash va konfiguratsiyalarni solishtirish.

Har bir embedding modeli va matn ko'rinishi (normalizatsiya qilingan / asl) uchun
pipeline bosqichlari alohida o'lchanadi:

    dense          — faqat embedding (kosinus)
    bm25           — faqat kalit so'z (prefiks stemming)
    hybrid         — dense + BM25, RRF bilan
    dense+rerank   — dense nomzodlar, reranker yakuniy tartib
    hybrid+rerank  — to'liq pipeline (ilovadagi standart)

Metrikalar: Hit@1, Hit@3, Hit@10 (to'g'ri sahifa top-k ichida), MRR@10, kechikish.
Salbiy so'rovlar (hujjatlarda yo'q mavzu) uchun eng yuqori foiz — kalibrlash tekshiruvi.

Ishlatish (src/ ichidan):
    uv run python -m evaluation.run_eval --models Metric-AI/UTE-1 BAAI/bge-m3 \\
        --report ../docs/evaluation/RESULTS.md
"""

import argparse
import hashlib
import json
import logging
import statistics
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

from engine.chunking import chunk_pages
from engine.embeddings import SentenceTransformerEmbedder
from engine.extraction import extract_pages
from engine.pipeline import Corpus, SearchConfig, SearchEngine
from engine.rerank import CrossEncoderReranker

ROOT = Path(__file__).resolve().parents[2]
logger = logging.getLogger("evaluation")


@dataclass(frozen=True)
class ChunkRef:
    document: str
    page: int
    text: str
    text_norm: str


@dataclass
class QueryResult:
    query_id: str
    query: str
    rank: int | None  # birinchi to'g'ri natija o'rni (1..10), topilmasa None
    top: list[tuple[str, int, float, str]]  # (hujjat, sahifa, foiz, parcha boshi)
    latency_ms: float


@dataclass
class ConfigResult:
    name: str
    results: list[QueryResult] = field(default_factory=list)
    negative_max: list[float] = field(default_factory=list)

    def hit(self, k: int) -> float:
        return sum(r.rank is not None and r.rank <= k for r in self.results) / len(self.results)

    @property
    def mrr(self) -> float:
        return statistics.mean(1 / r.rank if r.rank else 0 for r in self.results)

    @property
    def latency(self) -> float:
        return statistics.median(r.latency_ms for r in self.results)


# --- Ma'lumotlar --------------------------------------------------------------


def load_chunks(samples: Path) -> list[ChunkRef]:
    chunks: list[ChunkRef] = []
    for pdf in sorted(samples.glob("*.pdf")):
        t0 = time.perf_counter()
        pages = extract_pages(pdf)
        doc_chunks = chunk_pages(pages)
        chunks += [ChunkRef(pdf.name, c.page_number, c.text, c.text_norm) for c in doc_chunks]
        logger.info(
            "%s: %d sahifa, %d parcha (%.1fs)",
            pdf.name,
            len(pages),
            len(doc_chunks),
            time.perf_counter() - t0,
        )
    return chunks


def embed_cached(
    embedder: SentenceTransformerEmbedder, texts: list[str], cache_dir: Path
) -> np.ndarray:
    digest = hashlib.sha256("\x00".join(texts).encode()).hexdigest()[:16]
    path = cache_dir / f"{embedder.model_name.replace('/', '__')}__{digest}.npy"
    if path.exists():
        return np.load(path)
    t0 = time.perf_counter()
    vectors = embedder.embed_documents(texts)
    logger.info(
        "  %d parcha vektorlandi: %.1fs (%.1f parcha/s)",
        len(texts),
        time.perf_counter() - t0,
        len(texts) / (time.perf_counter() - t0),
    )
    cache_dir.mkdir(parents=True, exist_ok=True)
    np.save(path, vectors)
    return vectors


# --- Baholash -----------------------------------------------------------------


def first_relevant_rank(ranked: list[int], chunks: list[ChunkRef], expected: dict) -> int | None:
    pages = set(expected["pages"])
    for rank, idx in enumerate(ranked[:10], start=1):
        if chunks[idx].document == expected["document"] and chunks[idx].page in pages:
            return rank
    return None


def evaluate(
    engine: SearchEngine,
    corpus: Corpus,
    chunks: list[ChunkRef],
    spec: dict,
    use_reranker: bool,
    rerank_k: int = 10,
) -> list[ConfigResult]:
    configs = {
        "dense": None,
        "bm25": None,
        "hybrid": None,
        "dense+rerank": SearchConfig(use_lexical=False, rerank_k=rerank_k),
        "hybrid+rerank": SearchConfig(rerank_k=rerank_k),
    }
    if not use_reranker:
        configs = {k: v for k, v in configs.items() if "rerank" not in k}
    out = {name: ConfigResult(name) for name in configs}
    id_to_pos = {cid: pos for pos, cid in enumerate(corpus.ids)}

    def describe(ranked: list[int], percents: list[float]) -> list[tuple[str, int, float, str]]:
        return [
            (chunks[i].document, chunks[i].page, p, chunks[i].text[:140])
            for i, p in zip(ranked[:3], percents[:3], strict=False)
        ]

    for q in spec["queries"]:
        # 1-bosqich bitta marta: dense, bm25 va hybrid tartiblari shu natijadan olinadi
        t0 = time.perf_counter()
        r = engine.retrieve(corpus, q["query"])
        retrieve_ms = (time.perf_counter() - t0) * 1000
        bm25_ranked = [int(i) for i in np.argsort(-r.lexical)[:10] if r.lexical[i] > 0]
        stage1 = {"dense": r.dense_top, "bm25": bm25_ranked, "hybrid": r.candidates}
        for name, ranked in stage1.items():
            percents = [round(100 * float(r.dense[i]), 1) for i in ranked]
            out[name].results.append(
                QueryResult(
                    q["id"],
                    q["query"],
                    first_relevant_rank(ranked, chunks, q["expected"]),
                    describe(ranked, percents),
                    retrieve_ms,
                )
            )
        for name, cfg in configs.items():
            if cfg is None:
                continue
            t0 = time.perf_counter()
            results = engine.search(corpus, q["query"], config=cfg)
            ms = (time.perf_counter() - t0) * 1000
            ranked = [id_to_pos[c.chunk_id] for c in results]
            out[name].results.append(
                QueryResult(
                    q["id"],
                    q["query"],
                    first_relevant_rank(ranked, chunks, q["expected"]),
                    describe(ranked, [c.final_score for c in results]),
                    ms,
                )
            )

    for negative in spec.get("negatives", []):
        r = engine.retrieve(corpus, negative)
        for name in ("dense", "hybrid"):
            out[name].negative_max.append(round(100 * float(r.dense.max()), 1))
        for name, cfg in configs.items():
            if cfg is not None:
                results = engine.search(corpus, negative, config=cfg)
                out[name].negative_max.append(max(c.final_score for c in results))
    return list(out.values())


# --- Hisobot ------------------------------------------------------------------


def render_report(
    runs: dict[str, list[ConfigResult]],
    chunks: list[ChunkRef],
    spec: dict,
    detail: str = "hybrid+rerank",
) -> str:
    docs = sorted({c.document for c in chunks})
    lines = [
        "# Qidiruv sifatini baholash natijalari",
        "",
        f"Korpus: {len(docs)} ta PDF, {len(chunks)} ta parcha. "
        f"So'rovlar: {len(spec['queries'])} ta (parafraza), "
        f"salbiy so'rovlar: {len(spec.get('negatives', []))} ta.",
        "",
        "Hit@k — to'g'ri sahifa birinchi k natija ichida bo'lgan so'rovlar ulushi. "
        "MRR@10 — birinchi to'g'ri natija o'rniga teskari qiymatlarning o'rtachasi. "
        "Salbiy max% — hujjatlarda yo'q mavzu so'rovlarida ko'rsatilgan eng yuqori foiz "
        "(past bo'lishi kerak).",
        "",
        "| Model | Konfiguratsiya | Hit@1 | Hit@3 | Hit@10 | MRR@10 | Kechikish (median) "
        "| Salbiy max% |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for run_name, configs in runs.items():
        for c in configs:
            neg = f"{max(c.negative_max):.0f}%" if c.negative_max else "—"
            lines.append(
                f"| {run_name} | {c.name} | {c.hit(1):.2f} | {c.hit(3):.2f} | {c.hit(10):.2f} "
                f"| {c.mrr:.3f} | {c.latency:.0f} ms | {neg} |"
            )

    # Batafsil bo'lim — ILOVADAGI konfiguratsiya (birinchi model + `detail`), eng yuqori
    # metrikali emas: testchi ilovada aynan shu natijalarni ko'radi
    best_run = next(iter(runs))
    best = next(c for c in runs[best_run] if c.name == detail)
    lines += [
        "",
        f"## So'rovlar bo'yicha batafsil — ilovadagi konfiguratsiya: {best_run} / {best.name}",
        "",
    ]
    notes = {q["id"]: q for q in spec["queries"]}
    for r in best.results:
        mark = f"✅ {r.rank}-o'rinda" if r.rank else "❌ top-10 da yo'q"
        q = notes[r.query_id]
        lines += [
            f"### `{r.query}` — {mark}",
            f"*Kutilgan:* {q['expected']['document']}, sahifa {q['expected']['pages']} "
            f"— {q.get('note', '')}",
            "",
            "| # | Hujjat | Sahifa | Foiz | Parcha |",
            "|---|---|---|---|---|",
        ]
        for i, (doc, page, pct, text) in enumerate(r.top, start=1):
            snippet = text.replace("|", "/").replace("\n", " ")
            lines.append(f"| {i} | {doc} | {page} | {pct:.1f}% | {snippet}… |")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--models", nargs="+", default=["Metric-AI/UTE-1"])
    parser.add_argument("--forms", nargs="+", default=["norm"], choices=["norm", "raw"])
    parser.add_argument("--reranker", default="BAAI/bge-reranker-v2-m3")
    parser.add_argument("--no-rerank", action="store_true")
    parser.add_argument("--rerank-k", type=int, default=10)
    parser.add_argument("--device", default=None, help="cpu / mps / cuda (standart: avtomatik)")
    parser.add_argument("--samples", type=Path, default=ROOT / "docs" / "samples")
    parser.add_argument(
        "--detail",
        default="hybrid+rerank",
        help="batafsil bo'limda ko'rsatiladigan konfiguratsiya (ilovadagi standart)",
    )
    parser.add_argument("--queries", type=Path, default=Path(__file__).with_name("queries.yaml"))
    parser.add_argument("--models-dir", type=Path, default=ROOT / "data" / "models")
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--json", type=Path, default=None)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")

    spec = yaml.safe_load(args.queries.read_text())
    chunks = load_chunks(args.samples)
    reranker = None
    if not args.no_rerank:
        reranker = CrossEncoderReranker(
            args.reranker, device=args.device, cache_dir=str(args.models_dir)
        )

    runs: dict[str, list[ConfigResult]] = {}
    for model in args.models:
        embedder = SentenceTransformerEmbedder(
            model, device=args.device, cache_dir=str(args.models_dir)
        )
        engine = SearchEngine(embedder, reranker)
        for form in args.forms:
            texts = [c.text_norm if form == "norm" else c.text for c in chunks]
            vectors = embed_cached(embedder, texts, ROOT / "data" / "cache" / "eval")
            corpus = Corpus(
                ids=list(range(len(chunks))),
                texts=texts,
                texts_norm=[c.text_norm for c in chunks],
                embeddings=vectors,
                model_text_normalized=form == "norm",
            )
            run_name = f"{model.split('/')[-1]} ({form})"
            runs[run_name] = evaluate(
                engine, corpus, chunks, spec, reranker is not None, rerank_k=args.rerank_k
            )
            for c in runs[run_name]:
                logger.info(
                    "%-28s %-14s Hit@1=%.2f Hit@3=%.2f Hit@10=%.2f MRR=%.3f %5.0fms neg=%s",
                    run_name,
                    c.name,
                    c.hit(1),
                    c.hit(3),
                    c.hit(10),
                    c.mrr,
                    c.latency,
                    max(c.negative_max) if c.negative_max else "-",
                )
        del embedder, engine

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(render_report(runs, chunks, spec, detail=args.detail))
        logger.info("Hisobot: %s", args.report)
    if args.json:
        args.json.write_text(
            json.dumps(
                {
                    run: {
                        c.name: {
                            "hit1": c.hit(1),
                            "hit3": c.hit(3),
                            "hit10": c.hit(10),
                            "mrr": c.mrr,
                            "latency_ms": c.latency,
                            "negative_max": c.negative_max,
                            "ranks": {r.query_id: r.rank for r in c.results},
                            "top": {r.query_id: r.top for r in c.results},
                        }
                        for c in cfgs
                    }
                    for run, cfgs in runs.items()
                },
                indent=2,
                ensure_ascii=False,
            )
        )


if __name__ == "__main__":
    main()
