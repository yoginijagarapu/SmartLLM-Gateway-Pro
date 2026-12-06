
class ProviderHealthMonitor:
    """
    Monitors provider health using circuit-breaker states.
    """

    def __init__(self):
        self.provider_status = {}
        self.circuit_breakers = {}

    def register_provider(self, provider_name: str, circuit_breaker):
        """
        Register a provider and its circuit breaker.
        """

        self.circuit_breakers[provider_name] = circuit_breaker

        return self.update_status(
            provider_name,
            circuit_breaker
        )

    def update_status(self, provider_name: str, circuit_breaker):
        """
        Update health information using the current breaker state.
        """

        state = circuit_breaker.state

        if state == "CLOSED":
            status = "healthy"

        elif state == "HALF_OPEN":
            status = "recovering"

        else:
            status = "unhealthy"

        self.provider_status[provider_name] = {
            "provider": provider_name,
            "status": status,
            "circuit_state": state,
            "failure_count": circuit_breaker.failure_count
        }

        return self.provider_status[provider_name]

    def get_status(self, provider_name: str):
        """
        Refresh and return one provider's health status.
        """

        circuit_breaker = self.circuit_breakers.get(
            provider_name
        )

        if circuit_breaker is not None:
            circuit_breaker.refresh_state()

            return self.update_status(
                provider_name,
                circuit_breaker
            )

        return self.provider_status.get(
            provider_name,
            {
                "provider": provider_name,
                "status": "unknown",
                "circuit_state": "UNKNOWN",
                "failure_count": 0
            }
        )

    def get_all_statuses(self):
        """
        Refresh and return the health status of all registered providers.
        """

        for provider_name in self.circuit_breakers:
            self.get_status(provider_name)

        return self.provider_status


# Create one shared health monitor.
provider_health_monitor = ProviderHealthMonitor()
