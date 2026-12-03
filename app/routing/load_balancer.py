
class WeightedLoadBalancer:
    """
    Distributes provider selections using weighted round-robin.
    Providers with higher scores receive more selections.
    """

    def __init__(self):
        self.current_index = 0
        self.provider_sequence = []

    def select_provider(self, provider_scores: dict) -> str:

        if not provider_scores:
            raise ValueError(
                "No providers available for load balancing."
            )

        # Build a weighted sequence from provider scores.
        weighted_sequence = []

        for provider_name, score in provider_scores.items():

            if score <= 0:
                continue

            # Convert scores into selection weights.
            weight = max(1, round(score / 10))

            weighted_sequence.extend(
                [provider_name] * weight
            )

        if not weighted_sequence:
            raise ValueError(
                "No providers have a positive performance score."
            )

        # Reset index when the provider sequence changes.
        if weighted_sequence != self.provider_sequence:
            self.provider_sequence = weighted_sequence
            self.current_index = 0

        # Select the next provider.
        selected_provider = self.provider_sequence[
            self.current_index
        ]

        self.current_index = (
            self.current_index + 1
        ) % len(self.provider_sequence)

        return selected_provider


# Create one shared load balancer.
load_balancer = WeightedLoadBalancer()
