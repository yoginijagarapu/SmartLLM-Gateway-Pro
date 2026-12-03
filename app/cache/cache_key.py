
import hashlib
import json


def generate_cache_key(request) -> str:
    """
    Generate a unique cache key from an LLM request.
    """

    request_data = {
        "model": request.model,
        "provider": request.provider,
        "messages": [
            message.model_dump()
            for message in request.messages
        ],
        "temperature": request.temperature,
        "max_tokens": request.max_tokens
    }

    serialized_data = json.dumps(
        request_data,
        sort_keys=True
    )

    cache_key = hashlib.sha256(
        serialized_data.encode("utf-8")
    ).hexdigest()

    return cache_key
