from pydantic import BaseModel
from datetime import datetime


class UsageRecord(BaseModel):
    request_id: str
    provider: str
    model: str

    input_tokens: int
    output_tokens: int
    total_tokens: int

    estimated_cost: float

    latency_seconds: float = 0.0
    status: str = "success"
    error_message: str | None = None

    created_at: datetime
