
import asyncio
import httpx

from app.reliability.retry import retry_async


def test_retry_succeeds_after_failures():

    attempts = 0

    async def mock_operation():
        nonlocal attempts

        attempts += 1

        if attempts < 3:
            raise httpx.ConnectError(
                "Temporary network failure"
            )

        return "AI response successful"

    result = asyncio.run(
        retry_async(
            mock_operation,
            max_attempts=3,
            initial_delay=0
        )
    )

    assert result == "AI response successful"
    assert attempts == 3

