import pytest

from engine.retrieval import reciprocal_rank_fusion


def test_rrf_rewards_agreement_between_retrievers():
    fused = dict(reciprocal_rank_fusion([[1, 2, 3], [3, 1, 4]], k=60))
    assert max(fused, key=fused.get) == 1  # ikkalasida ham yuqorida
    assert fused[3] > fused[2]  # ikkinchi ro'yxatda birinchi
    assert fused[4] == pytest.approx(1 / 63)
