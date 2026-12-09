"""⑥a Dense va lexical natijalarni birlashtirish — Reciprocal Rank Fusion (RRF).

RRF ballarning o'zini emas, faqat O'RNINI ishlatadi: score(d) = Σ 1 / (k + rank_i(d)).
Shuning uchun turli shkaladagi ballarni (kosinus 0..1 va BM25 0..∞) normallashtirish
shart emas — bu RRF'ning asosiy afzalligi (Cormack va boshq., 2009; k=60 standart).

RRF bali faqat NOMZODLARNI tanlash uchun ishlatiladi. Foydalanuvchiga ko'rsatiladigan
foiz va yakuniy tartib boshqa, ma'noli balldan olinadi (qarang: ranking/scoring.py).
"""

from collections import defaultdict


def reciprocal_rank_fusion(rankings: list[list[int]], k: int = 60) -> list[tuple[int, float]]:
    """`rankings` — har biri eng yaxshisidan boshlab tartiblangan pozitsiyalar ro'yxati."""
    fused: dict[int, float] = defaultdict(float)
    for ranking in rankings:
        for rank, idx in enumerate(ranking, start=1):
            fused[idx] += 1.0 / (k + rank)
    return sorted(fused.items(), key=lambda item: item[1], reverse=True)
