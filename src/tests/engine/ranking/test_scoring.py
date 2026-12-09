from engine.ranking import cosine_percent, rerank_percent, sigmoid


def test_sigmoid_is_stable_for_large_values():
    assert sigmoid(1000) == 1.0
    assert sigmoid(-1000) == 0.0
    assert sigmoid(0) == 0.5


def test_percent_conversions():
    assert rerank_percent(0.0) == 50.0
    assert cosine_percent(0.75, floor=0.5) == 50.0
    assert cosine_percent(0.3, floor=0.5) == 0.0
    assert cosine_percent(1.2) == 100.0
