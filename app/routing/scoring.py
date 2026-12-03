
class ProviderScorer:
    """
    Calculates provider scores using latency, cost and reliability.
    Higher score means a better provider.
    """

    @staticmethod
    def calculate_score(
        metrics: dict,
        estimated_cost: float = None
    ) -> float:

        success_rate = metrics.get("success_rate", 0) or 0
        latency = metrics.get("average_latency_seconds")

        cost = (
            estimated_cost
            if estimated_cost is not None
            else metrics.get("average_estimated_cost")
        )

        if success_rate <= 0 or latency is None or cost is None:
            return 0.0

        latency_score = 1 / (1 + latency)
        cost_score = 1 / (1 + (cost * 1000))
        reliability_score = success_rate / 100

        final_score = (
            latency_score * 0.30
            + cost_score * 0.20
            + reliability_score * 0.50
        )

        return round(final_score * 100, 2)

    @staticmethod
    def calculate_task_aware_score(
        metrics: dict,
        task_fit_score: float = 1.0,
        estimated_cost: float = None
    ) -> float:

        if not 0.0 <= task_fit_score <= 1.0:
            raise ValueError(
                "task_fit_score must be between 0.0 and 1.0"
            )

        base_score = ProviderScorer.calculate_score(
            metrics,
            estimated_cost=estimated_cost
        )

        task_aware_score = base_score * task_fit_score

        return round(task_aware_score, 2)


provider_scorer = ProviderScorer()
