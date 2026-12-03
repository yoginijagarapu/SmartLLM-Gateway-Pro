import httpx

from app.providers.base import BaseLLMProvider
from app.schemas import ChatRequest, ChatResponse


class OpenAIProvider(BaseLLMProvider):

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

        self.base_url = (
            "https://api.openai.com/v1/chat/completions"
        )

    async def generate(
        self,
        request: ChatRequest
    ) -> ChatResponse:

        selected_model = (
            self.model if request.model == "default"
            else request.model
        )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": selected_model,
            "messages": [
                message.model_dump()
                for message in request.messages
            ],
            "temperature": request.temperature,
            "max_completion_tokens": request.max_tokens
        }

        async with httpx.AsyncClient(timeout=30.0) as client:

            response = await client.post(
                self.base_url,
                headers=headers,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

        
        usage = result.get("usage", {})

        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)
        total_tokens = usage.get(
            "total_tokens",
            input_tokens + output_tokens
)

        return ChatResponse(
            message=result["choices"][0]["message"]["content"],
            model=result["model"],
            provider="openai",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens
)
