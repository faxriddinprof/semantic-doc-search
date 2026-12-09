# Reranker kalibrlash va rerank_k tanlash

Embedding: `Metric-AI/UTE-1`, reranker: `BAAI/bge-reranker-v2-m3`, qurilma: `mps`.

## Logitlar taqsimoti

| | soni | median | 10-persentil | 90-persentil |
|---|---|---|---|---|
| mos parchalar | 109 | -0.59 | -4.20 | 3.57 |
| mos emas | 391 | -4.10 | -9.19 | 0.92 |

## Platt scaling: `p = sigmoid(0.289 · logit + -0.613)`

| | xom sigmoid | kalibrlangan |
|---|---|---|
| to'g'ri top-1 natija foizi (median) | 70.9% | 41.3% |
| to'g'ri top-1 natija foizi (min) | 14.3% | 24.4% |
| salbiy so'rovlar max foizi | 37.3% | 31.8% |

## rerank_k: sifat va tezlik

| Nomzodlar | k | Hit@1 | MRR@10 | Reranker vaqti (median) |
|---|---|---|---|---|
| dense | 5 | 0.64 | 0.705 | nan ms |
| dense | 10 | 0.77 | 0.873 | nan ms |
| dense | 15 | 0.77 | 0.867 | nan ms |
| dense | 20 | 0.77 | 0.867 | nan ms |
| hybrid | 5 | 0.68 | 0.799 | 400 ms |
| hybrid | 10 | 0.73 | 0.845 | 847 ms |
| hybrid | 15 | 0.73 | 0.842 | 1304 ms |
| hybrid | 20 | 0.73 | 0.842 | 1689 ms |

> Yuqoridagi vaqtlar Apple GPU (MPS) da. Server sharoitiga yaqin **CPU** o'lchovi
> (M3 Pro, PyTorch 5 oqim, fp32, max_length=512):

| Nomzodlar | k | Reranker vaqti CPU (median) |
|---|---|---|
| hybrid | 5 | 1378 ms |
| hybrid | 10 | 2806 ms |
| hybrid | 15 | 4279 ms |
| hybrid | 20 | 5534 ms |
| hybrid | 30 | 8294 ms |

Dinamik int8 kvantlash (qnnpack, ARM): 319 → 837 ms/parcha (sekinroq), ballar korrelyatsiyasi
0.99, lekin top-5 tartibi o'zgardi — rad etildi.

**Platt scaling xulosasi:** kalibrlangan foiz to'g'ri javoblarni 71% → 41% ga siqdi va salbiy
so'rovlardan (32%) yaxshiroq ajratmadi. Sabab: yorliqlar sahifa darajasida (bir sahifadagi
"kamroq mos" parchalar ham "mos" deb belgilangan) va to'plam kichik. Ilovada xom
`sigmoid(logit)` ishlatiladi: gibrid nomzodlar bilan salbiy so'rovlar max 12%.
