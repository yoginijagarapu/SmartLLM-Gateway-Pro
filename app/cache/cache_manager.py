
import time


class CacheManager:

    def __init__(self, ttl: int = 60):
        # Store cached responses in memory.
        self.cache = {}

        # Cache expiration time in seconds.
        self.ttl = ttl

    def get(self, key: str):
        """
        Retrieve a cached response if it has not expired.
        """

        cached_item = self.cache.get(key)

        if cached_item is None:
            return None

        value, expiration_time = cached_item

        # Check whether the cached response has expired.
        if time.time() > expiration_time:
            del self.cache[key]
            return None

        return value

    def set(self, key: str, value):
        """
        Store a response with an expiration time.
        """

        expiration_time = time.time() + self.ttl

        self.cache[key] = (
            value,
            expiration_time
        )

    def clear(self):
        """
        Remove all cached responses.
        """

        self.cache.clear()


# Create one shared cache manager.
cache_manager = CacheManager(ttl=60)
