from abc import ABC, abstractmethod

from app.schemas import ChatRequest, ChatResponse


class BaseLLMProvider(ABC):

    @abstractmethod
    async def generate(
        self,
        request: ChatRequest
    ) -> ChatResponse:
        """
        Generate an AI response using an LLM provider.
        """
        pass
