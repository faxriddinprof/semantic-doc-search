# Arxitektura

## Qatlamlar

```
┌──────────────────────────────────────────────────────────────┐
│  templates/ + static/        Frontend (Django templates, HTMX) │
├──────────────────────────────────────────────────────────────┤
│  src/apps/                   Django qatlami                   │
│    documents/  yuklash, indekslash, o'chirish, status          │
│    search/     qidiruv servisi, xotiradagi indeks              │
│    core/       ML modellar registri (yagona ko'prik)           │
├──────────────────────────────────────────────────────────────┤
│  src/engine/                 ML yadrosi — Django'siz           │
│    text → ingestion → retrieval → ranking → search             │
└──────────────────────────────────────────────────────────────┘
        src/evaluation/  — engine'ni haqiqiy PDF'larda o'lchaydi
```

**Asosiy qoida:** bog'liqlik faqat yuqoridan pastga. `apps` → `engine` ni chaqiradi,
`engine` hech qachon Django'ni, `apps` ni yoki `evaluation` ni import qilmaydi.
Bu qoida [`tests/engine/test_architecture.py`](../src/tests/engine/test_architecture.py)
bilan majburlanadi — buzilsa, test yiqiladi.

## Papkalar

```
src/
├── config/                     Django sozlamalari (barchasi env orqali, 12-factor)
│
├── apps/                       Django qatlami (HackSoft styleguide: services / selectors)
│   ├── core/
│   │   ├── ml.py               ML modellar registri: jarayonda 1 marta, thread-safe
│   │   └── management/commands/download_models.py
│   ├── documents/
│   │   ├── models.py           Document (status, progress), Chunk (matn + vektor)
│   │   ├── services/           YOZISH: upload · indexing · deletion
│   │   ├── selectors.py        O'QISH: ro'yxat, faol vazifalar
│   │   ├── tasks.py            fon vazifalari (worker)
│   │   └── views.py · forms.py · urls.py · admin.py
│   └── search/
│       ├── services.py         so'rov -> natijalar (fayl, sahifa, parcha, foiz)
│       ├── index.py            xotiradagi vektor indeks, hujjat o'zgarsa yangilanadi
│       └── views.py · urls.py
│
├── engine/                     ML yadrosi (pipeline tartibida)
│   ├── schemas.py              bosqichlar orasidagi ma'lumot turlari
│   ├── text/                   O'zbek matni (ML'siz qoidalar)
│   │   ├── charsets.py         alifbo jadvallari, gomogliflar — faqat ma'lumot
│   │   ├── script.py           kirill→lotin, gomoglif tiklash, mojibake, shrift xatolari
│   │   ├── cleaning.py         PDF artefaktlari, kolontitullar (ko'rsatiladigan matn)
│   │   └── normalize.py        qidiruv ko'rinishi (indeks va so'rov uchun bir xil)
│   ├── ingestion/              PDF → parchalar
│   │   ├── pdf.py              PyMuPDF + Tesseract OCR zaxirasi
│   │   └── chunking.py         sahifa ichida, gap chegarasida, overlap bilan
│   ├── retrieval/              1-bosqich: nomzodlar
│   │   ├── dense.py            embedding (bi-encoder), Embedder protokoli
│   │   ├── lexical.py          BM25 + prefiks stemming
│   │   └── fusion.py           Reciprocal Rank Fusion
│   ├── ranking/                2-bosqich: yakuniy tartib
│   │   ├── reranker.py         cross-encoder, Reranker protokoli
│   │   └── scoring.py          ball → foiz
│   └── search/                 orkestrator
│       ├── corpus.py           xotiradagi indeks (matn, vektorlar, BM25)
│       └── engine.py           SearchEngine: retrieve → rerank → top-k
│
├── evaluation/                 sifatni o'lchash
│   ├── queries.yaml            22 parafraza so'rov + 3 salbiy
│   ├── run_eval.py             Hit@k, MRR, kechikish; modellar va konfiguratsiyalar
│   └── calibrate.py            foiz kalibrlash, rerank_k tanlash
│
└── tests/                      kod strukturasini aynan takrorlaydi
    ├── fakes.py                soxta embedder/reranker (og'ir modelsiz testlar)
    ├── apps/                   Django testlari
    └── engine/                 text/ ingestion/ retrieval/ ranking/ search/ + test_architecture.py

templates/                      base, sahifalar (search/, documents/), components/
static/                         css/ (Tailwind), js/ (Alpine), vendor/ (htmx, alpine)
docs/                           architecture.md, evaluation/ (natijalar), samples/ (sinov PDF'lari)
```

## Dizayn qarorlari

* **Protokollar (`Embedder`, `Reranker`)** — model interfeys orqasida: UTE-1 ni bge-m3 ga
  almashtirish bitta env o'zgaruvchisi; testlarda soxta model ishlatiladi.
* **Har paketning ommaviy API'si** `__init__.py` da (`from engine.search import SearchEngine`).
  Tashqi kod ichki modul yo'llariga bog'lanmaydi — paket ichini erkin o'zgartirish mumkin.
* **`Corpus` va `SearchEngine` ajratilgan** — ma'lumot va algoritm. Bitta dvigatel bilan
  istalgan korpusni qidirish mumkin (ilovada ham, baholashda ham).
* **`charsets.py` — faqat ma'lumot.** Yangi gomoglif topilsa, faqat jadval o'zgaradi.
* **`apps/core/ml.py` — yagona ko'prik.** Modellar faqat shu yerda yaratiladi; web va worker
  jarayonlari ularni bir martadan yuklaydi.
