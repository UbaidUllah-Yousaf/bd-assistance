from fastapi import APIRouter, HTTPException

from app.models.schemas import AssistantChatRequest, AssistantChatResponse
from app.services import llm

router = APIRouter(tags=["assistant"])


@router.post("/assistant/chat", response_model=AssistantChatResponse)
def assistant_chat(payload: AssistantChatRequest) -> AssistantChatResponse:
    try:
        return llm.assistant_chat(payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        detail = str(exc)
        status = 503 if "overloaded" in detail.lower() or "unavailable" in detail.lower() else 500
        raise HTTPException(status_code=status, detail=detail) from exc
