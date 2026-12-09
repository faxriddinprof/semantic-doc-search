# Ma'noQidiruv

O'zbek tilidagi PDF hujjatlar bo'yicha semantik qidiruv. So'rov hujjatdagidan boshqa so'zlar bilan
yozilgan bo'lsa ham, ma'nosi yaqin joylar topiladi va fayl, sahifa, parcha hamda o'xshashlik foizi
bilan ko'rsatiladi.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.0-092E20?logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17%20%2B%20pgvector-4169E1?logo=postgresql&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-CPU-EE4C2C?logo=pytorch&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

![Qidiruv natijalari](docs/screenshots/02-ish-haqi.png)

---

## Ishga tushirish

Faqat **Docker** kerak. Python, kutubxonalar va baza qo'lda o'rnatilmaydi.

1. Repozitoriyni yuklab olish:

   ```bash
   git clone https://github.com/faxriddinprof/semantic-doc-search.git
   cd semantic-doc-search
   ```

2. Ishga tushirish:

   ```bash
   docker compose up --build -d
   ```

3. Brauzerda ochish: **http://localhost:8000**

**Kutiladigan vaqt** (birinchi marta; MacBook M3 Pro'da Docker bilan o'lchangan):

| Bosqich | Vaqt |
|---|---|
| `git clone` (sinov PDF'lari bilan ~10 MB) | < 1 daqiqa |
| Tizim paketlari (Tesseract), Python kutubxonalari, PostgreSQL obrazi | ~2–3 daqiqa |
| Modellarni yuklab olish (~4.5 GB) | ~6–7 daqiqa (internet tezligiga bog'liq) |
| Docker obrazini yig'ish | ~3 daqiqa |
| Konteynerlar ishga tushishi, modellar xotiraga yuklanishi | ~30 soniya |
| **Jami: clone'dan ishlaydigan sahifagacha** | **~12–15 daqiqa** |

Keyingi ishga tushirishlar bir necha soniya oladi: hamma narsa obrazda saqlanadi.
PDF indekslash vaqti hajmga bog'liq, CPU'da 83 sahifali hujjat ~4.5 daqiqa.

Boshqa foydali buyruqlar:

```bash
PORT=8080 docker compose up -d     # boshqa portda ishga tushirish
docker compose logs -f worker      # indekslash jarayonini kuzatish
docker compose down                # to'xtatish (ma'lumotlar saqlanib qoladi)
docker compose down -v             # to'xtatish va barcha ma'lumotlarni o'chirish
```

| | |
|---|---|
| Internet | faqat build paytida kerak; modellar obrazga yuklanadi |
| Jarayonlar | `db` (PostgreSQL + pgvector), `web` (gunicorn), `worker` (fonda indekslash) |
| Xotira | ~5 GB RAM. Kam resursli server uchun: `RERANKER_ENABLED=0` (−2.5 GB, sifat pasayadi) |
| Sinov fayllari | [`docs/samples/`](docs/samples/): 4 ta haqiqiy o'zbekcha PDF |

<details>
<summary>Lokal ishlab chiqish (dasturchilar uchun)</summary>

Kerak: [uv](https://docs.astral.sh/uv/) va Docker (faqat PostgreSQL uchun; u `127.0.0.1:5433` da ochiladi).

```bash
make install migrate    # uv sync + PostgreSQL konteyneri + migratsiyalar
make worker             # 1-terminal: fonda indekslash
make run                # 2-terminal: http://127.0.0.1:8000
make test               # 137 test, og'ir modellarsiz, ~2 s
make eval               # modellarni xotiradagi korpusda solishtirish
make eval-db            # ilovaning o'zini (PostgreSQL yo'li) o'lchash
make stats              # statistik tahlil (ishonch oraliqlari)
```
</details>

---

## Yondashuv

Ikki bosqichli gibrid qidiruv: arzon retriever'lar nomzodlarni topadi, cross-encoder ularni
ma'no bo'yicha qayta baholaydi.

```
Indekslash:  PDF ─► matn (PyMuPDF │ OCR) ─► normalizatsiya ─► parchalash ─► embedding ─► PostgreSQL

Qidiruv:     so'rov ─► normalizatsiya ─┬─► dense  (pgvector HNSW, kosinus)  top-50 ─┐
                                       └─► leksik (BM25, GIN indeks)         top-50 ─┴─► RRF ─► top-10
                                                                                          │
                                       natija: top-10, foiz bo'yicha  ◄── cross-encoder reranker
```

**Asosiy qarorlar:**

- **O'zbek matni uchun normalizatsiya** — eng katta sifat manbai. PDF'larda bir so'z 5 xil
  apostrof bilan, kirill yoki lotinda, kirill harflar orasida lotin harflar (gomoglif) bilan uchraydi.
  Hammasi indekslashda va so'rovda bir xil ko'rinishga keltiriladi, shu sababli kirillcha so'rov
  lotin hujjatni topadi va aksincha.
- **Gibrid nomzodlar.** Dense ma'noni topadi, BM25 aniq atama, raqam va ismlarni kafolatlaydi.
  Gibrid usul hujjatda yo'q mavzu so'rovlarida soxta ishonchni 37% dan 12% ga tushirdi.
- **Parcha sahifa ichida (~150 so'z)**, shuning uchun har natija aniq sahifaga bog'lanadi.
- **Vektorlar va matn bitta bazada: PostgreSQL + pgvector.** Alohida vektor DB (Qdrant va h.k.)
  sinxronlash muammosini qo'shardi; bu yerda hujjat, parcha va vektor bitta tranzaksiyada yoziladi.
  Dense qidiruv HNSW indeks bilan; bizning korpusda u aniq qidiruv bilan 50/50 bir xil natija berdi.
- **BM25 PostgreSQL ichida, lekin `ts_rank` emas.** `ts_rank`'da IDF yo'q va u sifatni tushirdi
  (MRR 0.845 → 0.803). GIN indeks mos parchalarni topadi, N/df/o'rtacha uzunlik SQL'da
  hisoblanadi, ball BM25 formulasi bilan, natija esa xotiradagi BM25 bilan aynan bir xil.
- **Modellar o'lchov asosida tanlangan**, taxmin bilan emas ([Baholash](#baholash)).

### Texnologiyalar

| Texnologiya | Turi | Maqsadi |
|---|---|---|
| **Django 6** | framework | veb-ilova, ORM, migratsiyalar |
| **PostgreSQL 17** + **pgvector** | DB, kengaytma | hujjatlar, parchalar, `vector(1024)` ustuni; HNSW (dense) va GIN (leksik) indekslar |
| **Django Tasks** + `django-tasks-db` | fon vazifalari | indekslash navbati DB'da; Redis/Celery shart emas |
| **PyMuPDF** | kutubxona | PDF'dan sahifama-sahifa matn ajratish |
| **Tesseract OCR** (uzb, uzb_cyrl) | dastur | skaner qilingan, matn qatlami yo'q sahifalar |
| **[Metric-AI/UTE-1](https://huggingface.co/Metric-AI/UTE-1)** | embedding modeli (568M) | matnni 1024 o'lchamli vektorga aylantirish; o'zbek tiliga moslab o'qitilgan |
| **[BAAI/bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3)** | cross-encoder modeli | top-10 nomzodni so'rov bilan birga o'qib, aniq baholash va foiz berish |
| **BM25** | algoritm (o'zimizda yozilgan) | kalit so'z bo'yicha qidiruv; 5 harfli prefiks o'zbek qo'shimchalari uchun stemming vazifasini bajaradi |
| **Reciprocal Rank Fusion** | algoritm | dense va BM25 ro'yxatlarini shkalasiz birlashtirish |
| **sentence-transformers**, **PyTorch** | kutubxona | modellarni ishga tushirish (CPU/GPU) |
| **HTMX** | JS kutubxona (~14 KB gzip) | sahifani yangilamasdan yuklash, status kuzatish, qidiruv |
| **gunicorn**, **whitenoise**, **Docker Compose** | infratuzilma | production server, statik fayllar, bitta buyruq bilan ishga tushirish |
| **uv**, **ruff**, **pytest** | dasturlash vositalari | qulflangan bog'liqliklar, linter, testlar |

### Kod tuzilishi

```
src/
├── engine/                 ML yadrosi — Django'ga bog'liq emas, alohida testlanadi
│   ├── text/               o'zbek matni: yozuv (kirill→lotin), apostrof, gomoglif, kolontitul
│   ├── ingestion/          PDF → sahifalar (OCR fallback) → parchalar
│   ├── retrieval/          dense embedder, BM25, RRF
│   ├── ranking/            cross-encoder reranker, foiz hisoblash
│   └── search/             Corpus + SearchEngine: pipeline'ni yig'adi
├── apps/                   Django qatlami (services = yozish, selectors = o'qish)
│   ├── core/               ML modellar registri (jarayonda bitta nusxa)
│   ├── documents/          yuklash, fon indekslash, o'chirish
│   └── search/             qidiruv servisi: pgvector + BM25 nomzodlari, engine'ga uzatish
├── config/                 sozlamalar (12-factor, env orqali)
├── evaluation/             so'rovlar to'plami, baholash, statistik tahlil
└── tests/                  137 test (PostgreSQL'da); struktura src/ ni takrorlaydi
templates/ · static/        UI (o'zbek tilida, yorug'/qorong'i rejim)
docker/ · Dockerfile        obraz, entrypoint, gunicorn
compose.dev.yml             lokal ishlab chiqishda bazani mashinaga ochish
docs/                       baholash hisobotlari, sinov PDF'lari, skrinshotlar
```

Qatlamlar bir yo'nalishda bog'langan: `apps → engine`, `engine` ichida
`text → ingestion → retrieval → ranking → search`. Qoida AST asosidagi test bilan tekshiriladi.

---

## O'xshashlik foizi

```
foiz = 100 · σ(logit) = 100 / (1 + e^(−logit)),   logit — cross-encoder bahosi (so'rov, parcha)
```

- **Tartib ham, foiz ham bitta balldan olinadi**, shuning uchun natijalar doim foiz bo'yicha kamayadi.
- Kosinus o'xshashlik ishlatilmadi: o'zbek matnlarida u deyarli doim 0.75–0.90 bo'ladi,
  aloqasiz so'rov ham «80%» ko'rinadi. Reranker bunday so'rovlarga 0–12% beradi.
- Platt scaling sinab ko'rildi va rad etildi: ajratish yaxshilanmadi, foizlar siqildi
  ([CALIBRATION.md](docs/evaluation/CALIBRATION.md)).
- Eng yaxshi natija < 20% bo'lsa, UI «aniq mos joy topilmadi» deb ogohlantiradi.

---

## Natijalar

Korpus: 4 PDF, 388 sahifa, 1174 parcha. Turli qiyinlikdagi hujjatlar: jadvalli 286 sahifali
darslik, eski shriftli **kirill** qo'llanma, sifatsiz OCR qilingan hisobot.
So'rovlar **parafraza**: hujjatdagi atamalar ataylab ishlatilmagan.

| So'rov | Hujjatdagi atama | Top-1 | To'g'ri javob o'rni |
|---|---|---|---|
| ish haqi qanday hisoblanadi | mehnatga haq to'lash | 137-bet · **89%** | 1 |
| davlat tili to'g'risidagi qonun qachon qabul qilingan | *(kirill hujjat)* | 18-bet · **100%** | 1 |
| ўқувчиларнинг ёзма нутқини ўстириш *(kirill so'rov)* | ёзма нутқ | 74-bet · 100% | 2 (42-bet, 100%) |
| kasal bo'lib ishga chiqmagan xodimga qancha to'lanadi | vaqtincha mehnatga layoqatsizlik nafaqasi | 141-bet · **53%** | 1 |
| xodimlarni maoshiga ko'ra to'rt teng guruhga bo'lish | kvartil (sifatsiz OCR) | 2-bet · **31%** | 1 |
| kosmik kemalar qanday uchadi *(hujjatlarda yo'q)* | — | **0%** + ogohlantirish | — (kutilganidek past) |

<table>
<tr>
<td><img src="docs/screenshots/03-davlat-tili.png" alt="Lotin so'rov, kirill hujjat"><br><sub>Lotin so'rov → kirill hujjat</sub></td>
<td><img src="docs/screenshots/04-kirill.png" alt="Kirill so'rov"><br><sub>Kirill so'rov</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/05-kasallik.png" alt="Parafraza"><br><sub>Parafraza: «kasal bo'lib…» → «layoqatsizlik nafaqasi»</sub></td>
<td><img src="docs/screenshots/06-kvartil.png" alt="Sifatsiz OCR"><br><sub>Sifatsiz OCR hujjat</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/07-negativ.png" alt="Hujjatda yo'q mavzu"><br><sub>Hujjatda yo'q mavzu: past foiz va ogohlantirish</sub></td>
<td><img src="docs/screenshots/01-documents.png" alt="Hujjatlar sahifasi"><br><sub>Hujjatlar: yuklash, status, o'chirish</sub></td>
</tr>
</table>

**Kuzatishlar.**
- Reranker'ning asosiy hissasi to'g'ri javobni top-10 ichidan **1-o'ringa** ko'tarish.
  Dense bosqichning o'zi ham top-10 da 100% topadi.
- Kirill↔lotin qidiruv normalizatsiya hisobiga ishlaydi; modelning o'zi buni kafolatlamaydi.
- Foiz kalibrlangan ehtimol emas, **nisbiy ishonch**. To'g'ri javob ba'zan 30–50% oladi
  (sifatsiz OCR, uzoq parafraza), aloqasiz so'rovlar esa 0–12% oralig'ida qoladi.

---

## Baholash

**Dizayn.** 22 ta parafraza so'rov, har biri uchun to'g'ri sahifa(lar) oldindan belgilangan
([`queries.yaml`](src/evaluation/queries.yaml)), hamda hujjatlarda yo'q mavzular bo'yicha
3 ta salbiy so'rov. Barcha konfiguratsiyalar **bir xil so'rovlarda** o'lchangan, shuning uchun
juftlangan solishtirish qo'llanadi.

**Metrikalar.** Hit@k: to'g'ri sahifa top-k ichida bo'lgan so'rovlar ulushi.
MRR@10: birinchi to'g'ri natija o'rniga teskari qiymatlar o'rtachasi.
**Ishonch oraliqlari:** Hit@k uchun Wilson 95% CI (kichik n uchun binomial ulush),
MRR uchun bootstrap 95% CI (10 000 qayta tanlash).

| Konfiguratsiya (UTE-1) | Hit@1 | Hit@10 | MRR@10 |
|---|---|---|---|
| BM25 (kalit so'z, bazaviy) | 0.41 [0.23, 0.61] | 0.82 [0.61, 0.93] | 0.547 [0.380, 0.712] |
| Dense | 0.59 [0.39, 0.77] | 1.00 [0.85, 1.00] | 0.696 [0.532, 0.849] |
| Gibrid (dense + BM25) | 0.55 [0.35, 0.73] | 1.00 [0.85, 1.00] | 0.721 [0.586, 0.848] |
| Dense + reranker | 0.77 [0.57, 0.90] | 1.00 [0.85, 1.00] | 0.873 [0.768, 0.964] |
| **Gibrid + reranker (ilovada)** | **0.73 [0.52, 0.87]** | **1.00 [0.85, 1.00]** | **0.845 [0.731, 0.947]** |

**Juftlangan testlar** (tanlangan tizim boshqalarga nisbatan; ΔMRR uchun paired bootstrap,
Hit@1 uchun aniq McNemar testi):

| Solishtirilgan | ΔMRR [95% CI] | Hit@1: faqat bizda / faqat unda | p (McNemar) |
|---|---|---|---|
| BM25 | **+0.298 [+0.133, +0.468]** | 8 / 1 | **0.039** |
| Dense | +0.149 [−0.039, +0.343] | 6 / 3 | 0.51 |
| Gibrid | +0.123 [−0.066, +0.302] | 8 / 4 | 0.39 |
| Dense + reranker | −0.028 [−0.085, +0.012] | 0 / 1 | 1.00 |

**Xulosalar.**
1. Kalit so'z qidiruvidan ustunlik **statistik ahamiyatli** (CI noldan yuqori, p < 0.05).
2. Reranker MRR'ni 0.72 dan 0.85 ga oshiradi, lekin n = 22 da bu farq CI ichida, ya'ni
   yo'nalishi izchil, biroq ahamiyatli deb da'vo qilinmaydi.
3. Gibrid va dense+reranker teng (ΔMRR CI nolni o'z ichiga oladi). Gibrid tanlandi, chunki salbiy
   so'rovlarda eng yuqori foizni **37% dan 12% ga** tushiradi va aniq atama/raqam so'rovlarida
   BM25 kafolat beradi. Bu to'plam parafrazalardan iborat bo'lgani uchun bu afzallik kam o'lchanadi.
4. Embedding modellari: UTE-1 ≈ bge-m3 (MRR 0.845 / 0.839) > multilingual-e5-base (0.738).

**Cheklov.** n = 22 ta so'rov kichik namuna: oraliqlar keng, ±0.05 dan kichik farqlarni ajratib
bo'lmaydi. So'rovlar muallif tomonidan tuzilgan (annotatsiya bir kishilik).
**Production yo'li alohida tekshirilgan.** Yuqoridagi raqamlar modellarni xotiradagi korpusda
solishtirish natijasi. Ilovaning o'zi (PostgreSQL: pgvector HNSW + SQL statistikali BM25) shu
22 so'rovda alohida o'lchandi va har bir so'rov bo'yicha **aynan bir xil o'rinlar** berdi
(MRR 0.845, Hit@10 1.00). HNSW top-50 nomzodlari aniq qidiruv bilan 50/50 mos keldi.

Qayta ishlab chiqarish: `make eval`, `make eval-db`, `make stats`.
Batafsil: [docs/evaluation/](docs/evaluation/README.md).

---

## Cheklovlar va yaxshilash

| Qachon yomon ishlaydi | Sababi | Yaxshilash yo'li |
|---|---|---|
| CPU'da sekin: qidiruv 6–9 s (Docker, CPU), GPU bilan ~0.8 s; 83 sahifa indekslash ~4.5 daqiqa | cross-encoder har nomzodni to'liq o'qiydi | GPU; ONNX/OpenVINO; avval tezkor gibrid natija (~50 ms), keyin reranker natijasi |
| Reranker ba'zan noto'g'ri parchaga 85–100% beradi (22 so'rovdan 6 tasida to'g'ri javob 2–4-o'rinda) | model o'zbek tiliga moslab o'qitilmagan | o'zbekcha (so'rov, parcha) juftliklarida fine-tune |
| Sifatsiz skaner | OCR so'zlarni buzadi, jadvallar matnga aylanadi | yuqori DPI, zamonaviy OCR (Surya, PaddleOCR), jadvallarni strukturali ajratish |
| Javob ikki sahifaga bo'lingan | parchalar sahifa ichida | sahifalararo «ko'prik» parchalar |
| Raqamli savollar («2019-yilda qancha?») | embedding raqamlarni yomon farqlaydi | raqamlar uchun BM25 og'irligini oshirish |
| Yuz minglab parcha | BM25 mos parchalarni Python'da ballaydi | BM25'ni DB ichida hisoblovchi kengaytma (ParadeDB pg_search); bir nechta worker |

---

## Qo'shimcha imkoniyatlar

Drag-and-drop va bir vaqtda bir nechta fayl yuklash · takror fayl (sha256) va soxta PDF'ni rad etish ·
real vaqtdagi indekslash progressi · natijani bosganda PDF **aynan o'sha sahifada** ochiladi ·
parchada so'rov so'zlarini ajratib ko'rsatish · hujjatlar bo'yicha filtr · ulashiladigan qidiruv
URL'i · yorug'/qorong'i rejim · `/` tugmasi bilan qidiruvga o'tish · JavaScript'siz ham ishlaydi.
