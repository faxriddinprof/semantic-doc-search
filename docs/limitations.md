# Cheklovlar va yaxshilash yo'llari

Tizim qachon yomon ishlaydi, nima sababdan va uni qanday yaxshilash mumkin.
Raqamlar o'lchangan: [baholash natijalari](evaluation/README.md).

| Qachon yomon ishlaydi | Sababi | Yaxshilash yo'li |
|---|---|---|
| CPU'da sekin: qidiruv 6–9 s (Docker, CPU), GPU bilan ~0.8 s; 83 sahifa indekslash ~4.5 daqiqa | cross-encoder har nomzodni to'liq o'qiydi | GPU; ONNX/OpenVINO; avval tezkor gibrid natija (~50 ms), keyin reranker natijasi |
| Reranker ba'zan noto'g'ri parchaga 85–100% beradi (22 so'rovdan 6 tasida to'g'ri javob 2–4-o'rinda) | model o'zbek tiliga moslab o'qitilmagan | o'zbekcha (so'rov, parcha) juftliklarida fine-tune |
| Sifatsiz skaner | OCR so'zlarni buzadi, jadvallar matnga aylanadi | yuqori DPI, zamonaviy OCR (Surya, PaddleOCR), jadvallarni strukturali ajratish |
| Javob ikki sahifaga bo'lingan | parchalar sahifa ichida | sahifalararo «ko'prik» parchalar |
| Raqamli savollar («2019-yilda qancha?») | embedding raqamlarni yomon farqlaydi | raqamlar uchun BM25 og'irligini oshirish |
| Yuz minglab parcha | BM25 mos parchalarni Python'da ballaydi | BM25'ni DB ichida hisoblovchi kengaytma (ParadeDB pg_search); bir nechta worker |
