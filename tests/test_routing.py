
import pytest

from app.routing.scoring import provider_scorer


@pytest.fixture
def sample_metrics():
    return {
        "success_rate": 100,
        "average_latency_seconds": 0.5,
        "average_estimated_cost": 0.0001
    }


def test_existing_provider_score(sample_metrics):
    score = provider_scorer.calculate_score(sample_metrics)

    assert score == 88.18


def test_task_aware_score(sample_metrics):
    score = provider_scorer.calculate_task_aware_score(
        sample_metrics,
        task_fit_score=0.8
    )

    assert score == 70.54


def test_full_task_fit_preserves_base_score(sample_metrics):
    base_score = provider_scorer.calculate_score(sample_metrics)

    task_score = provider_scorer.calculate_task_aware_score(
        sample_metrics,
        task_fit_score=1.0
    )

    assert task_score == base_score


def test_zero_task_fit_returns_zero(sample_metrics):
    score = provider_scorer.calculate_task_aware_score(
        sample_metrics,
        task_fit_score=0.0
    )

    assert score == 0.0


@pytest.mark.parametrize("invalid_score", [-0.1, 1.1, 2.0])
def test_invalid_task_fit_raises_error(sample_metrics, invalid_score):
    with pytest.raises(ValueError):
        provider_scorer.calculate_task_aware_score(
            sample_metrics,
            task_fit_score=invalid_score
        )
        

import importlib

router_module = importlib.import_module("app.routing.router")


def test_auto_routing_applies_task_fit_score(monkeypatch):

    class FakeProvider:
        model = "test-model"

    class FakeProviderManager:
        providers = {"groq": FakeProvider()}

        def get_provider(self, provider_name):
            return self.providers[provider_name]

    router = router_module.IntelligentRouter()
    router.provider_manager = FakeProviderManager()

    # Mock request classification.
    monkeypatch.setattr(
        router_module.request_classifier,
        "classify",
        lambda messages: "coding"
    )

    # No historical metrics: base score will be 50.
    monkeypatch.setattr(
        router_module,
        "get_provider_routing_metrics",
        lambda: []
    )

    # Mock cost estimation.
    monkeypatch.setattr(
        router_module.CostCalculator,
        "estimate_request_cost",
        lambda **kwargs: 0.0001
    )

    # Apply a task-fit score of 0.6.
    monkeypatch.setattr(
        router_module,
        "get_task_fit_score",
        lambda task, provider: 0.6
    )

    captured_scores = {}

    def fake_select_provider(scores):
        captured_scores.update(scores)
        return "groq"

    monkeypatch.setattr(
        router_module.load_balancer,
        "select_provider",
        fake_select_provider
    )

    selected = router.select_provider(
        routing_mode="auto",
        messages=[]
    )

    assert selected is router.provider_manager.providers["groq"]
    assert captured_scores["groq"] == 30.0


def test_manual_routing_remains_unchanged():

    class FakeProvider:
        pass

    class FakeProviderManager:
        def __init__(self):
            self.provider = FakeProvider()

        def get_provider(self, provider_name):
            assert provider_name == "groq"
            return self.provider

    router = router_module.IntelligentRouter()
    router.provider_manager = FakeProviderManager()

    selected = router.select_provider(
        routing_mode="manual",
        requested_provider="groq"
    )

    assert selected is router.provider_manager.provider
       
