# Ma'noQidiruv — o'zbekcha PDF'lar ichidan ma'no bo'yicha qidiruv

Django ilovasi: PDF'larni yuklaysiz, tizim ularni indekslaydi, so'ng so'z, ibora yoki butun gap
bo'yicha qidirasiz. So'rov hujjatdagidan **boshqa so'zlar** bilan yozilgan bo'lsa ham ma'nosi
yaqin joylar topiladi: fayl nomi, sahifa, matn parchasi va o'xshashlik foizi bilan, top-10.

![Qidiruv natijalari](docs/screenshots/02-ish-haqi.png)

* Pullik API yo'q: barcha modellar ochiq va lokal ishlaydi (CPU yetarli).
* Lotin va kirill yozuvi teng ishlaydi: kirillcha so'rov lotin hujjatda topiladi va aksincha.
* Skaner qilingan PDF'lar uchun OCR (Tesseract: o'zbek lotin va kirill, rus, ingliz).

---

## 1. Ishga tushirish

Kerak: **Docker** (Compose bilan). Python, kutubxonalar va baza qo'lda o'rnatilmaydi.

```bash
git clone <repo-url> && cd semantic-doc-search
docker compose up --build -d
```

So'ng brauzerda **http://localhost:8000** ni oching (port: `PORT=8080 docker compose up -d`).

* Birinchi build ~10-15 daqiqa davom etadi: modellar (~4.5 GB) obrazga yuklanadi. Keyin server
  ishlashi uchun internet kerak emas.
* Ikkita konteyner ishlaydi: `web` (gunicorn) va `worker` (PDF'larni fonda indekslaydi).
  Ma'lumotlar (`db.sqlite3`, yuklangan PDF'lar) `app-data` volume'ida saqlanadi.
* Xotira: ~5-6 GB RAM (web ~2.6 GB, worker ~2.5 GB — o'lchangan). Kam xotirali serverda `RERANKER_ENABLED=0 docker compose up -d`
  qo'llang: ~2 GB tejaladi, lekin sifat pasayadi (pastdagi jadvalga qarang).
* Sinov uchun tayyor o'zbekcha PDF'lar: [`docs/samples/`](docs/samples/). Ularni
  «Hujjatlar» sahifasiga tashlang.

<details>
<summary>Docker'siz (dasturchi uchun)</summary>

Kerak: [uv](https://docs.astral.sh/uv/). OCR uchun ixtiyoriy: `tesseract-ocr`.

```bash
make install migrate           # uv sync + migrate
make worker                    # 1-terminal: fon indekslash
make run                       # 2-terminal: http://127.0.0.1:8000
make test                      # 136 ta test, modellarsiz (soxta embedder), < 1 s
make eval                      # sifatni haqiqiy modellar bilan o'lchash
```
</details>

---

## 2. Yondashuv va nega aynan shu

```
PDF ─► matn ajratish ─► tozalash/normalizatsiya ─► parchalash ─► vektorlash ─► SQLite
       (PyMuPDF; matn       (kirill→lotin, apostrof,  (sahifa ichida,   (UTE-1)
        yo'q bo'lsa OCR)     gomoglif, kolontitul)     ~150 so'z)

So'rov ─► normalizatsiya ─► ┌ dense: UTE-1 kosinus (top-50) ┐
                            └ leksik: BM25 (top-50)         ┘─► RRF ─► top-10 nomzod
                                                                         │
                         natija (top-10, foiz bo'yicha) ◄── cross-encoder reranker
```

| Bosqich | Tanlov | Nega |
|---|---|---|
| Matn ajratish | **PyMuPDF** + **Tesseract** (faqat matn qatlami yo'q sahifada) | tez, sahifa raqamlari aniq; OCR faqat kerak joyda |
| Normalizatsiya | o'zimizning qoidalar (`engine/text`) | o'zbek PDF'larida kirill/lotin aralash, 5 xil apostrof (oʻ o' o' o` o´), eski shriftlar (ғ→Қ), kirill harf o'rnida lotin (gomoglif). Normalizatsiyasiz bir so'z 5 xil yozilib, qidiruv sifati keskin tushadi |
| Parchalash | sahifa ichida, gap chegarasida, ~150 so'z, 1 gap ustma-ust | natija aniq **sahifaga** bog'lanadi; 150 so'z modelning 512 token chegarasiga sig'adi |
| Embedding | **[Metric-AI/UTE-1](https://huggingface.co/Metric-AI/UTE-1)** (568M, XLM-R asosida, o'zbek tiliga moslab o'qitilgan) | 3 model solishtirildi (jadval pastda): UTE-1 va bge-m3 dense bosqichida teng, reranker bilan UTE-1 biroz yaxshiroq; e5-base ancha past |
| Leksik qidiruv | **BM25** (5 harfli prefiks = o'zbek qo'shimchalari uchun oddiy stemming) | aniq atama, raqam, ism bo'yicha kafolat; ma'nosiz so'rovlarda soxta "ishonch"ni pasaytiradi |
| Birlashtirish | **Reciprocal Rank Fusion** (k=60) | ballar shkalasi har xil (kosinus va BM25), RRF faqat o'rinlarni qo'shadi: sozlash talab qilmaydi |
| Qayta tartiblash | **[BAAI/bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3)** cross-encoder, top-10 | so'rov va parchani **birga** o'qiydi: MRR 0.72 → 0.85 |
| Vektor saqlash | SQLite (BLOB) + xotiradagi numpy matritsa | 6-7 PDF ≈ bir necha ming parcha: to'liq kosinus hisoblash ~1 ms. Alohida vektor DB (pgvector, Qdrant) bu hajmda faqat murakkablik qo'shadi |
| Fon vazifalari | Django 6 **Tasks** + `django-tasks-db` (navbat DB'da) | Redis/Celery shart emas; server qayta ishga tushsa vazifa yo'qolmaydi |
| Frontend | Django templates + **HTMX** (build bosqichisiz) | alohida frontend server yo'q; drag-and-drop, status polling, sahifani qayta yuklamasdan qidiruv |

Kod tuzilishi (batafsil: [docs/architecture.md](docs/architecture.md)):

```
src/
  engine/       ML yadrosi, Django'siz: text → ingestion → retrieval → ranking → search
                (qatlamlar chegarasi AST asosidagi test bilan majburlanadi)
  apps/         Django: core (model registri), documents (yuklash/indekslash), search
                services = yozish, selectors = o'qish (HackSoft styleguide)
  evaluation/   sifatni o'lchash: queries.yaml, run_eval.py, calibrate.py
  tests/        136 test; engine testlari haqiqiy PDF yaratib tekshiradi
templates/ static/   UI (o'zbek tilida, yorug'/qorong'i rejim)
```

---

## 3. O'xshashlik foizi qanday hisoblanadi

```
foiz = 100 · sigmoid(reranker_logit) = 100 / (1 + e^(−logit))
```

* Reranker (cross-encoder) so'rov va parchani bitta kirish sifatida o'qib, «shu parcha so'rovga
  javob beradimi?» degan savolga bitta son (logit) beradi. Sigmoid uni 0-100% oralig'iga o'tkazadi.
* **Tartib ham, foiz ham aynan shu bitta balldan olinadi.** Shuning uchun natijalar har doim
  foiz bo'yicha kamayish tartibida bo'ladi (engine darajasida kafolatlangan).
* Kosinus o'xshashlik foiz sifatida ishlatilmadi: o'zbek matnlarida u deyarli har doim
  0.75-0.90 oralig'ida bo'ladi, mavzuga aloqasiz so'rov ham «80%» ko'rinadi. Reranker esa
  aloqasiz so'rovlarda ~0-12% beradi (baholashda o'lchandi).
* Platt scaling (kalibrlash) sinab ko'rildi va rad etildi: foizlarni siqib yubordi, ajratish
  yaxshilanmadi ([CALIBRATION.md](docs/evaluation/CALIBRATION.md)).
* `RERANKER_ENABLED=0` bo'lsa, foiz = kosinus o'xshashlik × 100.
* Eng yaxshi natija 20% dan past bo'lsa, UI «aniq mos joy topilmadi» deb ogohlantiradi.

Foiz rangi: ≥70% yashil, 35-70% sariq, <35% kulrang.

---

## 4. Sinov natijalari

Hujjatlar: [`docs/samples/`](docs/samples/) — 4 ta haqiqiy o'zbekcha PDF (388 sahifa, 1174 parcha),
oddiydan murakkabgacha: lotin darslik (286 bet, jadvallar), **kirill** metodik qo'llanma (eski
shrift), sifatsiz OCR qilingan statistik hujjat va boshqalar.

Barcha so'rovlar **parafraza**: hujjatdagi so'zlar ataylab ishlatilmagan.

| # | So'rov | Kutilgan joy | Natija (top-3) | |
|---|---|---|---|---|
| 1 | ish haqi qanday hisoblanadi | tsue, 131-140 bet | **137 bet — 89%**, 141 — 82%, 146 — 80% | ✅ 1-o'rin |
| 2 | davlat tili to'g'risidagi qonun qachon qabul qilingan | ziyonet (kirill), 17-18 bet | **18 bet — 100%**, 18 — 89%, 17 — 84% | ✅ 1-o'rin, lotin so'rov → kirill hujjat |
| 3 | ўқувчиларнинг ёзма нутқини ўстириш *(kirill)* | ziyonet, 42-43 bet | 74 bet — 100%, **42 bet — 100%**, 42 — 99% | ✅ 2-o'rin |
| 4 | kasal bo'lib ishga chiqmagan xodimga qancha to'lanadi | tsue, 141-142 bet | **141 bet — 53%**, 141 — 38%, 143 — 4% | ✅ 1-o'rin (hujjatda: «vaqtincha mehnatga layoqatsizlik nafaqasi») |
| 5 | uskuna va binolarning eskirishini hisoblash yo'llari | tsue, 109-113 bet | 114 bet — 50%, **109 bet — 36%**, 118 — 34% | ✅ 2-o'rin (hujjatda: «amortizatsiya usullari») |
| 6 | xodimlarni maoshiga ko'ra to'rt teng guruhga bo'lish | stat_77, 2-7 bet | **2 bet — 31%**, 2 — 13%, 8 — 8% | ✅ 1-o'rin (hujjatda: «kvartil», sifatsiz OCR) |
| 7 | kosmik kemalar qanday uchadi *(hujjatlarda yo'q)* | — | eng yuqori **0%** + ogohlantirish | ✅ soxta ishonch yo'q |

Skrinshotlar: [01 hujjatlar](docs/screenshots/01-documents.png) ·
[1](docs/screenshots/02-ish-haqi.png) · [2](docs/screenshots/03-davlat-tili.png) ·
[3](docs/screenshots/04-kirill.png) · [4](docs/screenshots/05-kasallik.png) ·
[6](docs/screenshots/06-kvartil.png) · [7](docs/screenshots/07-negativ.png)

### Tizimli baholash (22 so'rov + 3 salbiy)

Faqat «ko'zda» tekshirish yetarli emas, shuning uchun baholash to'plami
([`queries.yaml`](src/evaluation/queries.yaml)) va skript (`make eval`) yozildi.
**Hit@k**: to'g'ri sahifa top-k ichida bo'lgan so'rovlar ulushi. **MRR**: birinchi to'g'ri
natija o'rniga teskari qiymatlar o'rtachasi.

| Model | Konfiguratsiya | Hit@1 | Hit@3 | Hit@10 | MRR@10 | Salbiy so'rovda max% |
|---|---|---|---|---|---|---|
| — | faqat BM25 (kalit so'z) | 0.41 | 0.73 | 0.82 | 0.547 | — |
| multilingual-e5-base | gibrid + reranker | 0.64 | 0.82 | 0.91 | 0.738 | 6% |
| bge-m3 | gibrid + reranker | 0.73 | 0.95 | 1.00 | 0.839 | 12% |
| UTE-1 | faqat dense | 0.59 | 0.73 | 1.00 | 0.696 | — |
| UTE-1 | gibrid (reranker'siz) | 0.55 | 0.91 | 1.00 | 0.721 | — |
| **UTE-1** | **gibrid + reranker (ilovada)** | **0.73** | **0.95** | **1.00** | **0.845** | **12%** |

Kalit so'z qidiruvi (BM25) to'g'ri sahifani faqat 41% hollarda 1-o'ringa chiqaradi, tanlangan
tizim esa 73% hollarda; top-10 ichida 22 tadan 22 tasi topiladi. To'liq natijalar, har bir
so'rov bo'yicha jadval va qarorlar: [docs/evaluation/](docs/evaluation/README.md).

---

## 5. Qachon yomon ishlaydi va qanday yaxshilash mumkin

| Holat | Nima bo'ladi | Yechim |
|---|---|---|
| **CPU'da sekinlik** | o'lchangan (Docker, faqat CPU, MacBook M3 Pro): qidiruv **6-9 s** (asosiy qismi — reranker), 83 sahifali PDF indekslash ~4.5 daqiqa. Apple GPU (MPS) bilan Docker'siz: qidiruv ~0.8 s | GPU (`ML_DEVICE=cuda`); ONNX/OpenVINO eksport; avval tezkor gibrid natijani (~50 ms) ko'rsatib, keyin reranker natijasini almashtirish |
| **Reranker ba'zan xato natijaga haddan ortiq ishonadi** | 22 so'rovdan 6 tasida to'g'ri javob 2-4 o'rinda, 1-o'rindagi noto'g'ri parcha 85-100% oladi; aksincha, to'g'ri javob ba'zan past foiz oladi | o'zbekcha (so'rov, parcha) juftliklarida reranker'ni fine-tune qilish; foizni «ehtimol» emas, nisbiy ishonch deb talqin qilish |
| **Sifatsiz skaner / OCR** | so'zlar buziladi (`ч` gohida `v`, gohida `u`), jadvallar matnga aylanib, ma'nosi yo'qoladi | yuqori DPI, Tesseract o'rniga zamonaviy OCR (PaddleOCR, Surya), jadvallarni alohida ajratish |
| **Javob bir nechta sahifaga bo'lingan** | parchalar sahifa ichida qilingani uchun sahifa chegarasidagi fikr ikkiga bo'linadi | sahifalararo «ko'prik» parchalar; qo'shni parchalarni kontekst sifatida qo'shish |
| **Juda qisqa so'rovlar (1 so'z)** | ma'no kam, natija leksik moslikka yaqin | bu holat uchun BM25 og'irligini oshirish; so'rovni kengaytirish (sinonimlar) |
| **Katta hajm** (minglab PDF) | xotiradagi to'liq kosinus va bitta SQLite yetmaydi | PostgreSQL + pgvector (HNSW) yoki Qdrant; worker'larni ko'paytirish |
| **Raqamli/jadvalli savollar** («2019-yilda qancha?») | embedding raqamlarni yaxshi farqlamaydi | jadvallarni strukturali ajratish, BM25'ga raqamlar uchun alohida og'irlik |
| **Rus yoki ingliz tilidagi hujjatlar** | ishlaydi (modellar ko'p tilli), lekin normalizatsiya o'zbek tiliga moslangan | til aniqlash va tilga mos normalizatsiya |

---

## 6. Qo'shimcha imkoniyatlar

* **Drag-and-drop**, bir vaqtda bir nechta fayl, yuklash progressi; takroriy fayl (sha256)
  va PDF bo'lmagan fayl (kengaytmasi `.pdf` bo'lsa ham) rad etiladi.
* **Indekslash progressi real vaqtda** (foiz bilan), xato bo'lsa sababi ko'rsatiladi.
* **Natijani bosganda PDF aynan o'sha sahifada ochiladi** (`#page=N`).
* So'rov so'zlari parchada **ajratib ko'rsatiladi** (qo'shimchalar va yozuvdan qat'i nazar).
* **Hujjatlar bo'yicha filtr**: qidiruvni tanlangan fayllar bilan cheklash.
* Qidiruv URL'da saqlanadi (`/?q=...`): natijani ulashish, orqaga qaytish ishlaydi.
* Yorug'/qorong'i rejim, `/` tugmasi bilan qidiruvga o'tish, mobil moslashuv.
* JavaScript o'chiq bo'lsa ham ishlaydi (oddiy formalar + redirect).
* Sifatni o'lchash infratuzilmasi: `make eval` 3 model va 5 konfiguratsiyani solishtiradi.

## Texnologiyalar

Python 3.12 · Django 6 · SQLite (WAL) · PyMuPDF · Tesseract OCR · sentence-transformers / PyTorch ·
UTE-1 · bge-reranker-v2-m3 · numpy (BM25, RRF o'zimizda yozilgan) · HTMX · gunicorn · whitenoise ·
uv · ruff · pytest · Docker Compose
