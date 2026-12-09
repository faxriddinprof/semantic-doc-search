import pytest

from engine.fusion import reciprocal_rank_fusion
from engine.scoring import cosine_percent, rerank_percent, sigmoid


def test_rrf_rewards_agreement_between_retrievers():
    fused = dict(reciprocal_rank_fusion([[1, 2, 3], [3, 1, 4]], k=60))
    assert max(fused, key=fused.get) == 1  # ikkalasida ham yuqorida
    assert fused[3] > fused[2]  # ikkinchi ro'yxatda birinchi
    assert fused[4] == pytest.approx(1 / 63)


def test_sigmoid_is_stable_for_large_values():
    assert sigmoid(1000) == 1.0
    assert sigmoid(-1000) == 0.0
    assert sigmoid(0) == 0.5


def test_percent_conversions():
    assert rerank_percent(0.0) == 50.0
    assert cosine_percent(0.75, floor=0.5) == 50.0
    assert cosine_percent(0.3, floor=0.5) == 0.0
    assert cosine_percent(1.2) == 100.0
