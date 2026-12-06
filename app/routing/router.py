
from app.core.provider_manager import provider_manager
from app.monitoring.database import get_provider_routing_metrics
from app.monitoring.cost_calculator import CostCalculator
from app.monitoring.provider_health import provider_health_monitor

from app.routing.scoring import provider_scorer
from app.routing.load_balancer import load_balancer
from app.routing.request_classifier import request_classifier
from app.routing.task_preferences import get_task_fit_score


class IntelligentRouter:
    """
    Selects LLM providers using health checks, request classification,
    performance scoring, task-aware suitability, cost estimation
    and weighted load balancing.
    """

    def __init__(self):
        self.provider_manager = provider_manager

    def select_provider(
        self,
        routing_mode: str = "auto",
        requested_provider: str = "groq",
        messages: list = None,
        request_model: str = "default",
        max_tokens: int = 500
    ):

        routing_mode = routing_mode.lower()

        # Manual routing remains unchanged.
        if routing_mode == "manual":
            return self.provider_manager.get_provider(
                requested_provider
            )

        # Automatic routing.
        elif routing_mode == "auto":

            request_type = request_classifier.classify(
                messages or []
            )

            print(f"Request category: {request_type}")

            configured_providers = (
                self.provider_manager.providers
            )

            if not configured_providers:
                raise ValueError(
                    "No LLM providers are configured."
                )

            # Check provider health before scoring.
            available_providers = {}

            for provider_name, provider in configured_providers.items():

                health = provider_health_monitor.get_status(
                    provider_name
                )

                print(
                    f"{provider_name} health: "
                    f"{health['status']} "
                    f"({health['circuit_state']})"
                )

                # Exclude providers whose circuit is OPEN.
                if health["status"] == "unhealthy":
                    print(
                        f"Skipping unhealthy provider: "
                        f"{provider_name}"
                    )
                    continue

                # Healthy, recovering and unknown providers
                # remain eligible for automatic routing.
                available_providers[provider_name] = provider

            if not available_providers:
                raise ValueError(
                    "No healthy or recovering providers "
                    "are available for automatic routing."
                )

            # Retrieve historical provider metrics.
            provider_metrics = get_provider_routing_metrics()

            metrics_by_provider = {
                item["provider"]: item
                for item in provider_metrics
            }

            provider_scores = {}

            for provider_name, provider in available_providers.items():

                metrics = metrics_by_provider.get(
                    provider_name
                )

                selected_model = (
                    provider.model
                    if request_model == "default"
                    else request_model
                )

                # Estimate the cost of the current request.
                estimated_cost = None

                try:
                    estimated_cost = (
                        CostCalculator.estimate_request_cost(
                            provider=provider_name,
                            model=selected_model,
                            messages=messages or [],
                            max_tokens=max_tokens
                        )
                    )

                    print(
                        f"{provider_name} estimated cost: "
                        f"${estimated_cost}"
                    )

                except ValueError as exc:
                    print(
                        f"Cost estimation unavailable for "
                        f"{provider_name}: {exc}"
                    )

                # Get provider suitability for this task.
                task_fit_score = get_task_fit_score(
                    request_type,
                    provider_name
                )

                print(
                    f"{provider_name} task fit score: "
                    f"{task_fit_score}"
                )

                # Calculate the base provider score.
                if metrics is None:
                    base_score = 50.0

                else:
                    base_score = provider_scorer.calculate_score(
                        metrics,
                        estimated_cost=estimated_cost
                    )

                # Apply task-aware scoring.
                score = round(
                    base_score * task_fit_score,
                    2
                )

                if score > 0:
                    provider_scores[provider_name] = score

                print(
                    f"{provider_name} provider score: {score}"
                )

            if not provider_scores:
                raise ValueError(
                    "No eligible providers have a positive "
                    "routing score."
                )

            # Select provider using weighted round-robin.
            selected_provider_name = (
                load_balancer.select_provider(
                    provider_scores
                )
            )

            print(
                f"Selected provider: {selected_provider_name}"
            )

            return self.provider_manager.get_provider(
                selected_provider_name
            )

        else:
            raise ValueError(
                f"Unsupported routing mode: {routing_mode}"
            )


# Create one shared intelligent router.
intelligent_router = IntelligentRouter()
