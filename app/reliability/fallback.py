
import logging

logger = logging.getLogger(__name__)


async def execute_with_fallback(
    primary_provider,
    fallback_providers,
    request
):
    """
    Try the primary provider first.
    If it fails, try configured fallback providers.
    """

    providers = [primary_provider] + fallback_providers

    last_error = None

    for provider in providers:
        try:
            response = await provider.generate(request)

            logger.info(
                "Request successfully handled by %s",
                response.provider
            )

            return response

        except Exception as exc:
            last_error = exc

            logger.warning(
                "Provider %s failed: %s",
                provider.__class__.__name__,
                str(exc)
            )

    raise RuntimeError(
        "All configured providers failed."
    ) from last_error
