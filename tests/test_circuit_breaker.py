
import asyncio
import pytest

from app.reliability.circuit_breaker import (
    CircuitBreaker,
    CircuitBreakerOpenError
)


def test_circuit_opens_after_three_failures():

    breaker = CircuitBreaker(
        failure_threshold=3,
        recovery_timeout=30
    )

    async def failing_operation():
        raise RuntimeError("Provider failed")

    async def run_test():

        for _ in range(3):
            with pytest.raises(RuntimeError):
                await breaker.call(failing_operation)

        assert breaker.state == "OPEN"

        with pytest.raises(CircuitBreakerOpenError):
            await breaker.call(failing_operation)

    asyncio.run(run_test())


def test_circuit_closes_after_successful_recovery():

    breaker = CircuitBreaker(
        failure_threshold=2,
        recovery_timeout=0
    )

    async def failing_operation():
        raise RuntimeError("Provider failed")

    async def successful_operation():
        return "Provider recovered"

    async def run_test():

        for _ in range(2):
            with pytest.raises(RuntimeError):
                await breaker.call(failing_operation)

        assert breaker.state == "OPEN"

        result = await breaker.call(successful_operation)

        assert result == "Provider recovered"
        assert breaker.state == "CLOSED"

    asyncio.run(run_test())
