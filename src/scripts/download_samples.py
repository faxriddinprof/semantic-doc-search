"""Sinov uchun ishlatilgan ochiq o'zbekcha PDF'larni `data/samples/` ga yuklab oladi.

Fayllar repozitoriyga qo'shilmaydi (mualliflik huquqi va hajm), faqat manbalari saqlanadi.
Ishlatish:  uv run python src/scripts/download_samples.py
"""

import urllib.request
from pathlib import Path

SAMPLES = {
    # Oddiy: 7 sahifa, lotin, statistika metodikasi (OCR qilingan)
    "stat_ilova.pdf": "https://lib.stat.uz/images/ilova_p87236.pdf",
    # O'rtacha: 83 sahifa, KIRILL, eski shrift (ѐ, ғ -> Қ almashinuvi)
    "ziyonet_1468.pdf": "https://api.ziyonet.uz/api/uzc/library/download?book_id=1468",
    # Murakkab: 286 sahifa, jadvallar, aralash apostroflar va gomogliflar
    "tsue_moliyaviy.pdf": "https://ebook.tsue.uz/public/ebooks/moliyaviy-va-boshqaruv-hisobi-AJp8VPXj/download/4f444579",
    # Stress-test: 12 sahifa, sifatsiz OCR (lotin so'zlar ichida kirill harflar)
    "stat_77.pdf": "https://lib.stat.uz/images/metodika/77-buyruq--ilova_compressed.pdf",
}

TARGET = Path(__file__).resolve().parents[2] / "data" / "samples"


def main() -> None:
    TARGET.mkdir(parents=True, exist_ok=True)
    for name, url in SAMPLES.items():
        path = TARGET / name
        if path.exists():
            print(f"bor: {name}")
            continue
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=120) as response:
            path.write_bytes(response.read())
        print(f"yuklandi: {name} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
