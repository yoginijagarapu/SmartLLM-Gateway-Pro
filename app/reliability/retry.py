
import asyncio
import logging

import httpx


logger = logging.getLogger(__name__)


async def retry_async(
    operation,
    max_attempts: int = 3,
    initial_delay: float = 1.0
):
    """
    Retry an asynchronous operation when a temporary
    network or server error occurs.
    """

    for attempt in range(1, max_attempts + 1):

        try:
            return await operation()

        except httpx.TimeoutException:

            logger.warning(
                "Request timed out. Attempt %s/%s",
                attempt,
                max_attempts
            )

            if attempt == max_attempts:
                raise

        except httpx.TransportError:

            logger.warning(
                "Network error. Attempt %s/%s",
                attempt,
                max_attempts
            )

            if attempt == max_attempts:
                raise

        except httpx.HTTPStatusError as exc:

            status_code = exc.response.status_code

            retryable = (
                status_code == 429
                or status_code in (500, 502, 503, 504)
            )

            if not retryable or attempt == max_attempts:
                raise

            logger.warning(
                "Temporary HTTP error %s. Attempt %s/%s",
                status_code,
                attempt,
                max_attempts
            )

        if attempt < max_attempts:

            delay = initial_delay * (2 ** (attempt - 1))

            logger.info(
                "Retrying after %s seconds...",
                delay
            )

            await asyncio.sleep(delay)

