
import time


class CircuitBreakerOpenError(Exception):
    """Raised when the circuit breaker is open."""

    pass


class CircuitBreaker:

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 30.0
    ):

        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self.failure_count = 0
        self.state = "CLOSED"
        self.opened_at = None

    def refresh_state(self):
        """
        Move an OPEN circuit to HALF_OPEN when its
        recovery timeout has expired.
        """

        if self.state == "OPEN" and self.opened_at is not None:

            elapsed_time = time.monotonic() - self.opened_at

            if elapsed_time >= self.recovery_timeout:
                self.state = "HALF_OPEN"

        return self.state

    async def call(self, operation):

        # Refresh the state before checking availability.
        self.refresh_state()

        # Reject requests while the circuit is still open.
        if self.state == "OPEN":
            raise CircuitBreakerOpenError(
                "Circuit breaker is OPEN. "
                "Provider temporarily unavailable."
            )

        try:

            result = await operation()

        except Exception:

            self.failure_count += 1

            if (
                self.state == "HALF_OPEN"
                or self.failure_count >= self.failure_threshold
            ):

                self.state = "OPEN"
                self.opened_at = time.monotonic()

            raise

        else:

            # Successful request resets the circuit.
            self.failure_count = 0
            self.state = "CLOSED"
            self.opened_at = None

            return result
