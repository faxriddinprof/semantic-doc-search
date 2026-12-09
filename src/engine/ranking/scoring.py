"""⑦ Yakuniy ballni o'xshashlik foiziga aylantirish.

Muhim invariant: natijalar tartibi va ko'rsatiladigan foiz BITTA balldan olinadi,
shuning uchun ekranda tartib va foiz hech qachon bir-biriga zid bo'lmaydi.

* Reranker yoqilgan:  foiz = 100 · sigmoid(logit). Cross-encoder "so'rov va parcha
  mosmi?" degan savolga ikkilik tasnif sifatida o'qitilgan, shuning uchun sigmoid
  chiqishi "moslik ehtimoli" sifatida talqin qilinadi.
* Reranker o'chirilgan: foiz = kalibrlangan kosinus o'xshashlik (quyida).
"""

import math


def sigmoid(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    z = math.exp(x)
    return z / (1.0 + z)


def rerank_percent(logit: float) -> float:
    return round(100.0 * sigmoid(logit), 1)


def cosine_percent(cosine: float, floor: float = 0.0, ceil: float = 1.0) -> float:
    """Kosinusni [floor, ceil] oralig'idan 0..100 ga chiziqli o'tkazadi.

    Zamonaviy embedding modellarida aloqasiz matnlar ham 0.3-0.5 kosinus beradi,
    shuning uchun `floor` model uchun kalibrlanadi (evaluation/ natijalariga ko'ra).
    """
    value = (cosine - floor) / (ceil - floor)
    return round(100.0 * min(1.0, max(0.0, value)), 1)
