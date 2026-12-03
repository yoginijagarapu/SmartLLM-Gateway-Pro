
import asyncio

from types import SimpleNamespace

from app.reliability.fallback import execute_with_fallback


class MockProvider:

    def __init__(self, name, should_fail=False):
        self.name = name
        self.should_fail = should_fail

    async def generate(self, request):

        if self.should_fail:
            raise RuntimeError(f"{self.name} failed")

        return SimpleNamespace(
            message="Fallback response successful",
            provider=self.name
        )


def test_fallback_provider_succeeds():

    primary = MockProvider(
        name="groq",
        should_fail=True
    )

    fallback = MockProvider(
        name="openai",
        should_fail=False
    )

    async def run_test():

        response = await execute_with_fallback(
            primary_provider=primary,
            fallback_providers=[fallback],
            request=None
        )

        assert response.provider == "openai"
        assert response.message == "Fallback response successful"

    asyncio.run(run_test())


def test_primary_provider_succeeds_without_fallback():

    primary = MockProvider(
        name="groq",
        should_fail=False
    )

    fallback = MockProvider(
        name="openai",
        should_fail=False
    )

    async def run_test():

        response = await execute_with_fallback(
            primary_provider=primary,
            fallback_providers=[fallback],
            request=None
        )

        assert response.provider == "groq"

    asyncio.run(run_test())
