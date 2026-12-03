
from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=5000,
        description="User request for the AI agent"
    )


class AgentResponse(BaseModel):
    success: bool
    response: str
