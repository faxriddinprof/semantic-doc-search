# Semantic Doc Search

O'zbek tilidagi PDF hujjatlar ichidan **ma'no bo'yicha** qidiruv: so'rov hujjatdagidan
boshqacha so'zlar bilan yozilsa ham, eng yaqin joylar (fayl, sahifa, parcha, foiz) topiladi.

> 🚧 Ishlab chiqilmoqda. To'liq yo'riqnoma, yondashuv va baholash natijalari keyinroq qo'shiladi.

## Loyiha tuzilishi

```
src/
  config/        Django sozlamalari
  apps/          Django qatlami: core (ML registri), documents, search
  engine/        ML yadrosi (Django'siz): text → ingestion → retrieval → ranking → search
  evaluation/    qidiruv sifatini o'lchash
  tests/         kod strukturasini takrorlaydi
templates/ static/   frontend
docs/            arxitektura, baholash natijalari, sinov PDF'lari
```

Batafsil: [docs/architecture.md](docs/architecture.md).
