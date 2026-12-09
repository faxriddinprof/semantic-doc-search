# Qidiruv sifatini baholash: xulosa va qarorlar

Barcha raqamlar haqiqiy o'zbekcha PDF'larda o'lchangan (4 hujjat, 388 sahifa, 1174 parcha).
Fayllar repozitoriyda: [docs/samples/](../samples/).

| Daraja | Hujjat | Xususiyati |
|---|---|---|
| Oddiy | `stat_ilova.pdf` (7 sahifa) | lotin, OCR qilingan |
| O'rtacha | `ziyonet_1468.pdf` (83 sahifa) | **kirill**, eski shrift (ѐ, ғ→Қ, cp1251 mojibake) |
| Murakkab | `tsue_moliyaviy.pdf` (286 sahifa) | jadvallar, aralash apostroflar, 1223 gomoglifli so'z |
| Stress-test | `stat_77.pdf` (12 sahifa) | sifatsiz OCR: lotin so'z ichida kirill harflar |

Baholash to'plami: [`src/evaluation/queries.yaml`](../../src/evaluation/queries.yaml) —
22 ta **parafraza** so'rov (hujjatdagi so'zlar ataylab ishlatilmagan) + 3 ta salbiy so'rov.
Qayta ishga tushirish: `make eval` (yoki `src/` ichida `uv run python -m evaluation.run_eval`).

## Asosiy natijalar (rerank_k = 10)

| Model | Konfiguratsiya | Hit@1 | Hit@3 | Hit@10 | MRR@10 | Salbiy max% |
|---|---|---|---|---|---|---|
| — | faqat BM25 | 0.41 | 0.73 | 0.82 | 0.547 | — |
| multilingual-e5-base | hybrid + rerank | 0.64 | 0.82 | 0.91 | 0.738 | 6% |
| bge-m3 | hybrid + rerank | 0.73 | 0.95 | 1.00 | 0.839 | 12% |
| UTE-1 | faqat dense | 0.59 | 0.73 | 1.00 | 0.696 | — |
| UTE-1 | hybrid (RRF) | 0.55 | 0.91 | 1.00 | 0.721 | — |
| UTE-1 | dense + rerank | 0.77 | 0.95 | 1.00 | 0.873 | 37% |
| **UTE-1** | **hybrid + rerank (tanlangan)** | **0.73** | **0.95** | **1.00** | **0.845** | **12%** |

To'liq jadval va har bir so'rov natijalari: [RESULTS.md](RESULTS.md).
Kalibrlash va rerank_k tahlili: [CALIBRATION.md](CALIBRATION.md).

## Qarorlar

1. **Embedding: `Metric-AI/UTE-1`.** Dense bosqichda bge-m3 bilan teng (MRR 0.70 / 0.71),
   reranker bilan biroz yaxshiroq; ikkalasi ham top-10 da 100% topadi. e5-base 3 barobar tez,
   lekin dense sifati ancha past (Hit@10 0.77).
2. **Gibrid nomzodlar (dense + BM25, RRF).** dense+rerank MRR'da 0.03 yuqori (22 so'rovda
   bu bitta so'rov farqi — statistik ahamiyatsiz), lekin gibrid ikki narsada aniq yutadi:
   aloqasiz mavzu so'rovlarida eng yuqori foiz **37% → 12%**, va aniq atama/raqamli
   so'rovlarda (schyot raqami, ism) BM25 kafolat beradi — bizning to'plam ataylab
   parafrazalardan iborat, shuning uchun bu afzallikni kam o'lchaydi.
3. **Reranker `bge-reranker-v2-m3`, k = 10.** Reranker MRR'ni 0.72 → 0.85 ga oshiradi.
   k > 10 sifatni oshirmaydi, vaqtni chiziqli oshiradi.
4. **Foiz = 100·sigmoid(reranker logiti).** Platt scaling sinab ko'rildi va rad etildi:
   foizlarni siqib yubordi (to'g'ri javob medianasi 71% → 41%) va ajratishni yaxshilamadi.
5. **Normalizatsiya qilingan matn modelga beriladi.** Asl (kirill) matn bilan dense biroz
   yaxshi, lekin salbiy so'rovlarda reranker 56% gacha "ishonch" berdi (normda 37%).

## Ma'lum cheklovlar

* **CPU'da reranker sekin**: ~280-300 ms/parcha (M3 Pro, 5 oqim) → k=10 da ~3 s.
  int8 dinamik kvantlash ARM'da 2.6 barobar SEKINLASHTIRDI va top-5 tartibini o'zgartirdi —
  rad etildi (x86 fbgemm'da tekshirilmagan). Yechim UI'da: avval tezkor gibrid natija (~50 ms),
  so'ng reranker natijasi.
* **Sifatsiz OCR**: `ч` gohida `v`, gohida `u` o'rnida — xavfsiz tuzatib bo'lmaydi.
* **Reranker ba'zan xato natijaga haddan ortiq ishonadi**: 22 so'rovdan 6 tasida to'g'ri javob
  2-4 o'rinda, 1-o'rindagi noto'g'ri parcha esa 85-100% oladi (masalan, «erkin fikr aytadigan
  faol usul» -> adabiyot darsligi haqidagi sahifa, 98%). Aksincha, to'g'ri javob ba'zan past
  foiz oladi (ta'til haqi — 14%). Foiz "moslik ehtimoli" emas, nisbiy ishonch darajasi.
* **Kichik to'plam**: 22 so'rov — konfiguratsiyalar orasidagi 0.03 MRR farq shovqin darajasida.
