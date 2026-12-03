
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

        # Use current request cost when available.
        # Otherwise, use historical average cost.
        cost = (
            estimated_cost
            if estimated_cost is not None
            else metrics.get("average_estimated_cost")
        )

        # Providers without successful requests cannot be selected.
        if success_rate <= 0 or latency is None or cost is None:
            return 0.0

        # Normalize latency and cost into quality scores.
        latency_score = 1 / (1 + latency)
        cost_score = 1 / (1 + (cost * 1000))

        reliability_score = success_rate / 100

        # Weighted score.
        final_score = (
            latency_score * 0.30
            + cost_score * 0.20
            + reliability_score * 0.50
        )

        return round(final_score * 100, 2)


provider_scorer = ProviderScorer()
