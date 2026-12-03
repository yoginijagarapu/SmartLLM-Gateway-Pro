from app.config import settings
from app.providers.base import BaseLLMProvider
from app.providers.groq_provider import GroqProvider
from app.providers.openai_provider import OpenAIProvider


class ProviderManager:

    def __init__(self):
        self.providers: dict[str, BaseLLMProvider] = {}

        if settings.GROQ_API_KEY:
            self.providers["groq"] = GroqProvider(
                api_key=settings.GROQ_API_KEY,
                model=settings.GROQ_MODEL
            )

        if settings.OPENAI_API_KEY:
            self.providers["openai"] = OpenAIProvider(
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL
            )

    def get_provider(self, provider_name: str) -> BaseLLMProvider:

        provider_name = provider_name.lower()

        if provider_name not in self.providers:
            raise ValueError(
                f"Provider '{provider_name}' is not configured."
            )

        return self.providers[provider_name]


provider_manager = ProviderManager()
