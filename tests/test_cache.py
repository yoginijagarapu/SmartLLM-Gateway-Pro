
import time

from types import SimpleNamespace

from app.cache.cache_manager import CacheManager
from app.cache.cache_key import generate_cache_key


def test_cache_stores_and_retrieves_response():

    cache = CacheManager(ttl=60)

    cache.set("test_key", "Hello World")

    result = cache.get("test_key")

    assert result == "Hello World"


def test_cache_returns_none_for_missing_key():

    cache = CacheManager(ttl=60)

    result = cache.get("missing_key")

    assert result is None


def test_cache_expires_after_ttl():

    cache = CacheManager(ttl=1)

    cache.set("test_key", "Hello World")

    time.sleep(2)

    result = cache.get("test_key")

    assert result is None


def test_cache_clear():

    cache = CacheManager(ttl=60)

    cache.set("test_key", "Hello World")

    cache.clear()

    assert cache.get("test_key") is None


def test_identical_requests_generate_same_cache_key():

    request1 = SimpleNamespace(
        model="default",
        provider="groq",
        messages=[
            SimpleNamespace(
                model_dump=lambda: {
                    "role": "user",
                    "content": "What is Python?"
                }
            )
        ],
        temperature=0.7,
        max_tokens=200
    )

    request2 = SimpleNamespace(
        model="default",
        provider="groq",
        messages=[
            SimpleNamespace(
                model_dump=lambda: {
                    "role": "user",
                    "content": "What is Python?"
                }
            )
        ],
        temperature=0.7,
        max_tokens=200
    )

    key1 = generate_cache_key(request1)
    key2 = generate_cache_key(request2)

    assert key1 == key2


def test_different_requests_generate_different_cache_keys():

    request1 = SimpleNamespace(
        model="default",
        provider="groq",
        messages=[
            SimpleNamespace(
                model_dump=lambda: {
                    "role": "user",
                    "content": "What is Python?"
                }
            )
        ],
        temperature=0.7,
        max_tokens=200
    )

    request2 = SimpleNamespace(
        model="default",
        provider="groq",
        messages=[
            SimpleNamespace(
                model_dump=lambda: {
                    "role": "user",
                    "content": "What is Java?"
                }
            )
        ],
        temperature=0.7,
        max_tokens=200
    )

    key1 = generate_cache_key(request1)
    key2 = generate_cache_key(request2)

    assert key1 != key2

