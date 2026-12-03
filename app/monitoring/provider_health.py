
class ProviderHealthMonitor:
    """
    Monitors provider health using circuit-breaker states.
    """

    def __init__(self):
        self.provider_status = {}

    def update_status(self, provider_name: str, circuit_breaker):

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

        return self.provider_status


# Create one shared health monitor.
provider_health_monitor = ProviderHealthMonitor()
