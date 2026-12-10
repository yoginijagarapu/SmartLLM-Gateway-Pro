
from pydantic import BaseModel, Field
from typing import Literal


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    model: str = Field(
        default="default",
        description="Name of the LLM model"
    )
    
    provider: Literal["groq", "openai"] = Field(
        default="groq",
        description="LLM provider to use"
    )
    
    routing_mode: Literal["auto", "manual"] = Field(
        default="manual",
        description="Choose automatic or manual provider routing"
    )

    messages: list[Message]
    bypass_cache: bool = Field(
    default=False,
    description="Skip cached responses and generate a fresh response"
    )

    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0
    )

    max_tokens: int = Field(
        default=500,
        gt=0
    )


class ChatResponse(BaseModel):
    message: str
    model: str
    provider: str

    request_id: str | None = None

    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0

    estimated_cost: float = 0.0
    
    cache_hit: bool = False