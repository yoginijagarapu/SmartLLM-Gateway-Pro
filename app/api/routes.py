from fastapi import APIRouter, HTTPException
from app.schemas import ChatRequest, ChatResponse
from app.core.gateway import process_chat

router = APIRouter()


@router.post("/v1/chat/completions", response_model=ChatResponse)
async def chat_completions(request: ChatRequest):
    try:
        return await process_chat(request)
    except Exception as exc:
        import logging
        logging.exception("Chat completion failed")
        
        raise HTTPException(
            status_code=502,
            detail=f"LLM provider error: {str(exc)}"
        )
