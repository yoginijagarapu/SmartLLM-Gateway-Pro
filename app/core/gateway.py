
import time
import uuid
import logging
from datetime import datetime, timezone

from app.schemas import ChatRequest, ChatResponse
from app.core.provider_manager import provider_manager

from app.monitoring.cost_calculator import CostCalculator
from app.monitoring.usage_schema import UsageRecord
from app.monitoring.usage_logger import log_usage

from app.reliability.retry import retry_async
from app.reliability.circuit_breaker import CircuitBreaker
from app.reliability.fallback import execute_with_fallback

from app.cache.cache_manager import cache_manager
from app.cache.cache_key import generate_cache_key

from app.routing.router import intelligent_router
from app.monitoring.provider_health import provider_health_monitor

logger = logging.getLogger(__name__)


circuit_breakers = {
    name: CircuitBreaker(
        failure_threshold=3,
        recovery_timeout=30
    )
    for name in provider_manager.providers
}


# Register all configured providers with the health monitor.
for name, breaker in circuit_breakers.items():
    provider_health_monitor.register_provider(
        name,
        breaker
    )


async def process_chat(request: ChatRequest) -> ChatResponse:

    # STEP 1: Generate cache key.
    cache_key = generate_cache_key(request)

    # STEP 2: Check cache unless bypass is requested.
    if not request.bypass_cache:
        cached_response = cache_manager.get(cache_key)

        if cached_response is not None:
            logger.info("Cache HIT: Returning stored response")

            return cached_response.model_copy(
                update={
                    "request_id": str(uuid.uuid4()),
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "total_tokens": 0,
                    "estimated_cost": 0.0,
                    "cache_hit": True
                }
            )
    else:
        logger.info(
            "Cache bypass requested: Calling LLM provider"
        )

    logger.info("Cache MISS: Calling LLM provider")

    # STEP 3: Select provider and log selection failures.
    start_time = time.perf_counter()

    try:
        primary_provider = intelligent_router.select_provider(
            routing_mode=request.routing_mode,
            requested_provider=request.provider,
            messages=request.messages,
            request_model=request.model,
            max_tokens=request.max_tokens
        )

        primary_name = next(
            name
            for name, provider in provider_manager.providers.items()
            if provider is primary_provider
        )

    except Exception as exc:

        latency_seconds = round(
            time.perf_counter() - start_time,
            4
        )

        failed_usage_record = UsageRecord(
            request_id=str(uuid.uuid4()),
            provider=request.provider,
            model=request.model,
            input_tokens=0,
            output_tokens=0,
            total_tokens=0,
            estimated_cost=0.0,
            latency_seconds=latency_seconds,
            status="failed",
            error_message=str(exc)[:1000],
            created_at=datetime.now(timezone.utc)
        )

        try:
            log_usage(failed_usage_record)
        except Exception:
            logger.exception(
                "Failed to save provider-selection failure"
            )

        raise

    # STEP 4: Find fallback providers.
    fallback_providers = [
        provider
        for name, provider in provider_manager.providers.items()
        if name != primary_name
    ]

    # STEP 5: Add retry and circuit breaker.
    async def call_provider(provider):

        provider_name = next(
            name
            for name, configured_provider
            in provider_manager.providers.items()
            if configured_provider is provider
        )

        breaker = circuit_breakers[provider_name]

        async def operation():
            return await retry_async(
                lambda: provider.generate(request),
                max_attempts=3,
                initial_delay=1
            )

        try:
            response = await breaker.call(operation)

        except Exception:
            provider_health_monitor.update_status(
                provider_name, breaker
            )
            raise

        else:
            provider_health_monitor.update_status(
                provider_name, breaker
            )
            return response

    class ProviderWrapper:

        def __init__(self, provider):
            self.provider = provider

        async def generate(self, request):
            return await call_provider(self.provider)

    wrapped_primary = ProviderWrapper(primary_provider)

    wrapped_fallbacks = [
        ProviderWrapper(provider)
        for provider in fallback_providers
    ]

    # STEP 6: Execute provider and measure latency.
    start_time = time.perf_counter()

    try:
        response = await execute_with_fallback(
            primary_provider=wrapped_primary,
            fallback_providers=wrapped_fallbacks,
            request=request
        )

    except Exception as exc:

        latency_seconds = round(
            time.perf_counter() - start_time,
            4
        )

        failed_usage_record = UsageRecord(
            request_id=str(uuid.uuid4()),
            provider=primary_name,
            model=getattr(
                primary_provider,
                "model",
                request.model
            ),
            input_tokens=0,
            output_tokens=0,
            total_tokens=0,
            estimated_cost=0.0,
            latency_seconds=latency_seconds,
            status="failed",
            error_message=str(exc)[:1000],
            created_at=datetime.now(timezone.utc)
        )

        try:
            log_usage(failed_usage_record)
        except Exception:
            logger.exception(
                "Failed to save failed-request usage record"
            )

        logger.error(
            "All provider attempts failed: %s",
            str(exc)
        )

        raise

    latency_seconds = round(
        time.perf_counter() - start_time,
        4
    )

    # STEP 7: Generate request ID.
    request_id = str(uuid.uuid4())

    # STEP 8: Calculate estimated cost.
    estimated_cost = CostCalculator.calculate_cost(
        provider=response.provider,
        model=response.model,
        input_tokens=response.input_tokens,
        output_tokens=response.output_tokens
    )

    # STEP 9: Save successful usage.
    usage_record = UsageRecord(
        request_id=request_id,
        provider=response.provider,
        model=response.model,
        input_tokens=response.input_tokens,
        output_tokens=response.output_tokens,
        total_tokens=response.total_tokens,
        estimated_cost=estimated_cost,
        latency_seconds=latency_seconds,
        status="success",
        error_message=None,
        created_at=datetime.now(timezone.utc)
    )

    log_usage(usage_record)

    # STEP 10: Update response.
    response.request_id = request_id
    response.estimated_cost = estimated_cost
    response.cache_hit = False

    # STEP 11: Store successful response in cache.
    cache_manager.set(cache_key, response)

    return response
