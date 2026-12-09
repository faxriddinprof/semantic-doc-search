"""Qidiruv dvigateli yadrosi — Django'siz toza Python + ML.

Paketlar pipeline tartibida, bog'liqlik faqat yuqoridan pastga:

    text/       O'zbek matni: yozuv, tozalash, normalizatsiya     (hech narsaga bog'liq emas)
    ingestion/  PDF -> sahifalar -> parchalar                     (-> text)
    retrieval/  1-bosqich, nomzodlar: dense, BM25, RRF            (-> text)
    ranking/    2-bosqich, yakuniy tartib va foiz: reranker       (mustaqil)
    search/     orkestrator: Corpus + SearchEngine                (-> hammasi)
    schemas.py  bosqichlar orasidagi umumiy ma'lumot turlari

Django qatlami (apps/) engine'ni chaqiradi, engine esa Django'ni HECH QACHON import
qilmaydi (tests/engine/test_architecture.py buni tekshiradi). Shu tufayli yadroni alohida
test qilish va evaluation/ orqali baholash mumkin.
"""
