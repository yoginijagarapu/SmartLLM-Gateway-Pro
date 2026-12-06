
import pytest

from app.reliability.circuit_breaker import CircuitBreaker
from app.monitoring.provider_health import ProviderHealthMonitor
from app.routing import router as router_module


class FakeProvider:
    model = "test-model"


class FakeProviderManager:

    def __init__(self, providers):
        self.providers = providers

    def get_provider(self, provider_name):
        return self.providers[provider_name]


def prepare_router(monkeypatch, providers, health_statuses):

    router = router_module.IntelligentRouter()
    router.provider_manager = FakeProviderManager(providers)

    monkeypatch.setattr(
        router_module.request_classifier,
        "classify",
        lambda messages: "coding"
    )

    monkeypatch.setattr(
        router_module,
        "get_provider_routing_metrics",
        lambda: []
    )

    monkeypatch.setattr(
        router_module.CostCalculator,
        "estimate_request_cost",
        lambda **kwargs: 0.0001
    )

    monkeypatch.setattr(
        router_module,
        "get_task_fit_score",
        lambda task, provider: 1.0
    )

    monkeypatch.setattr(
        router_module.provider_health_monitor,
        "get_status",
        lambda name: {
            "provider": name,
            "status": health_statuses[name],
            "circuit_state": health_statuses[name].upper(),
            "failure_count": 0
        }
    )

    return router


def test_auto_routing_skips_unhealthy_provider(monkeypatch):

    providers = {
        "groq": FakeProvider(),
        "openai": FakeProvider()
    }

    health_statuses = {
        "groq": "unhealthy",
        "openai": "healthy"
    }

    router = prepare_router(
        monkeypatch,
        providers,
        health_statuses
    )

    selected = router.select_provider(
        routing_mode="auto",
        messages=[]
    )

    assert selected is providers["openai"]


def test_auto_routing_allows_recovering_provider(monkeypatch):

    providers = {
        "groq": FakeProvider()
    }

    health_statuses = {
        "groq": "recovering"
    }

    router = prepare_router(
        monkeypatch,
        providers,
        health_statuses
    )

    selected = router.select_provider(
        routing_mode="auto",
        messages=[]
    )

    assert selected is providers["groq"]


def test_auto_routing_fails_when_all_providers_unhealthy(monkeypatch):

    providers = {
        "groq": FakeProvider(),
        "openai": FakeProvider()
    }

    health_statuses = {
        "groq": "unhealthy",
        "openai": "unhealthy"
    }

    router = prepare_router(
        monkeypatch,
        providers,
        health_statuses
    )

    with pytest.raises(
        ValueError,
        match="No healthy or recovering providers"
    ):
        router.select_provider(
            routing_mode="auto",
            messages=[]
        )


def test_health_monitor_detects_recovered_provider(monkeypatch):

    monitor = ProviderHealthMonitor()

    breaker = CircuitBreaker(
        failure_threshold=3,
        recovery_timeout=30
    )

    breaker.state = "OPEN"
    breaker.failure_count = 3
    breaker.opened_at = 100.0

    monitor.register_provider("groq", breaker)

    # Simulate that the recovery timeout has passed.
    monkeypatch.setattr(
        "app.reliability.circuit_breaker.time.monotonic",
        lambda: 131.0
    )

    status = monitor.get_status("groq")

    assert status["status"] == "recovering"
    assert status["circuit_state"] == "HALF_OPEN"
