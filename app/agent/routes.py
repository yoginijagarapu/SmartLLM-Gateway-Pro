
import logging

from fastapi import APIRouter, HTTPException

from app.agent.agent import ai_agent
from app.agent.schemas import AgentRequest, AgentResponse


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/v1/agent",
    tags=["AI Agent"]
)


@router.post("/run", response_model=AgentResponse)
async def run_agent(request: AgentRequest):

    try:
        result = await ai_agent.run(request.message)
        return result

    except Exception as exc:
        logger.exception("AI agent request failed")

        raise HTTPException(
            status_code=502,
            detail=f"AI agent error: {str(exc)}"
        )
