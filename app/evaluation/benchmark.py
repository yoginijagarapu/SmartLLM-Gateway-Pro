
import time
import asyncio

from app.core.provider_manager import provider_manager
from app.schemas import ChatRequest, Message


class LatencyBenchmark:

    def measure(self, operation):
        """Measure execution time of a synchronous operation."""

        start_time = time.perf_counter()

        try:
            result = operation()
            elapsed_time = time.perf_counter() - start_time

            return {
                "success": True,
                "result": result,
                "latency_seconds": round(elapsed_time, 4)
            }

        except Exception as exc:
            elapsed_time = time.perf_counter() - start_time

            return {
                "success": False,
                "error": str(exc),
                "latency_seconds": round(elapsed_time, 4)
            }


class ProviderBenchmark:

    async def benchmark_provider(
        self,
        provider_name: str,
        question: str
    ):
        """Measure one configured provider."""

        start_time = time.perf_counter()

        try:
            provider = provider_manager.get_provider(provider_name)

            request = ChatRequest(
                model="default",
                provider=provider_name,
                routing_mode="manual",
                messages=[
                    Message(
                        role="user",
                        content=question
                    )
                ]
            )

            response = await provider.generate(request)

            latency = time.perf_counter() - start_time

            return {
                "provider": provider_name,
                "success": True,
                "response": response.message,
                "model": response.model,
                "latency_seconds": round(latency, 4)
            }

        except Exception as exc:

            latency = time.perf_counter() - start_time

            return {
                "provider": provider_name,
                "success": False,
                "error": str(exc),
                "latency_seconds": round(latency, 4)
            }

    async def compare_providers(self, question: str):
        """Benchmark all currently configured providers."""

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        provider_names = list(provider_manager.providers.keys())

        if not provider_names:
            raise ValueError("No providers are configured.")

        results = []

        for provider_name in provider_names:
            result = await self.benchmark_provider(
                provider_name,
                question
            )
            results.append(result)

        return {
            "question": question,
            "total_providers": len(provider_names),
            "results": results
        }


latency_benchmark = LatencyBenchmark()
provider_benchmark = ProviderBenchmark()
