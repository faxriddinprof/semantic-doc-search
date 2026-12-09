"""⑥b Nomzodlarni cross-encoder bilan qayta tartiblash (bge-reranker-v2-m3).

Bi-encoder (embedding) so'rov va parchani ALOHIDA kodlaydi — tez, lekin ular
orasidagi nozik bog'liqlikni ko'rmaydi. Cross-encoder ikkalasini BIRGA o'qiydi —
aniqroq, lekin har juftlik uchun to'liq model hisobi kerak, shuning uchun faqat
birinchi bosqichdan o'tgan top-N nomzodga qo'llanadi.
"""

import logging
from typing import Protocol

logger = logging.getLogger(__name__)


class Reranker(Protocol):
    def score(self, query: str, passages: list[str]) -> list[float]:
        """Har bir parcha uchun xom (logit) ball — qanchalik katta, shunchalik mos."""
        ...


class CrossEncoderReranker:
    def __init__(
        self,
        model_name: str,
        *,
        device: str | None = None,
        batch_size: int = 16,
        max_length: int = 512,
        cache_dir: str | None = None,
    ) -> None:
        from sentence_transformers import CrossEncoder

        self.model_name = model_name
        self.batch_size = batch_size
        self._model = CrossEncoder(
            model_name, device=device, max_length=max_length, cache_folder=cache_dir
        )
        logger.info("Reranker yuklandi: %s (device=%s)", model_name, self._model.device)

    def score(self, query: str, passages: list[str]) -> list[float]:
        if not passages:
            return []
        import torch

        logits = self._model.predict(
            [(query, passage) for passage in passages],
            batch_size=self.batch_size,
            activation_fn=torch.nn.Identity(),  # xom logit; sigmoid scoring.py da
            show_progress_bar=False,
        )
        return [float(x) for x in logits]
