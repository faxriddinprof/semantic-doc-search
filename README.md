# Semantic Doc Search

O'zbek tilidagi PDF hujjatlar ichidan **ma'no bo'yicha** qidiruv: so'rov hujjatdagidan
boshqacha so'zlar bilan yozilsa ham, eng yaqin joylar (fayl, sahifa, parcha, foiz) topiladi.

> 🚧 Ishlab chiqilmoqda. To'liq yo'riqnoma, yondashuv va baholash natijalari keyinroq qo'shiladi.

## Loyiha tuzilishi

```
src/
  config/          Django sozlamalari (env orqali)
  apps/documents/  PDF yuklash, ro'yxat, o'chirish, indekslash statusi
  apps/search/     Qidiruv servisi va xotiradagi vektor indeks
  engine/          Django'siz ML yadrosi: extraction → normalize → chunking →
                   embeddings + BM25 → fusion → rerank → scoring
  evaluation/      Qidiruv sifatini o'lchash (Recall@k, MRR)
  tests/
templates/         Django shablonlari (HTMX + Alpine.js + Tailwind)
static/            CSS/JS manbalari
```
