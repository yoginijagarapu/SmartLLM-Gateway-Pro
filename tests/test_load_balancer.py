import pytest
from app.routing.load_balancer import WeightedLoadBalancer


def test_higher_scored_provider_gets_more_selections():
    balancer = WeightedLoadBalancer()

    scores = {
        "groq": 80,
        "openai": 60
    }

    selections = [
        balancer.select_provider(scores)
        for _ in range(14)
    ]

    assert selections.count("groq") == 8
    assert selections.count("openai") == 6


def test_single_provider_is_selected_every_time():
    balancer = WeightedLoadBalancer()

    scores = {"groq": 80}

    selections = [
        balancer.select_provider(scores)
        for _ in range(5)
    ]

    assert selections == ["groq"] * 5


def test_empty_provider_scores_raise_error():
    balancer = WeightedLoadBalancer()

    with pytest.raises(ValueError):
        balancer.select_provider({})


def test_zero_scores_raise_error():
    balancer = WeightedLoadBalancer()

    with pytest.raises(ValueError):
        balancer.select_provider({"groq": 0})

