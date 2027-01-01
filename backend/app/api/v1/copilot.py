from fastapi import APIRouter, Depends, HTTPException, status
from groq import GroqError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.copilot import CopilotChatRequest, CopilotChatResponse
from app.services.copilot import chat_with_copilot


router = APIRouter(prefix="/copilot", tags=["Industrial Copilot"])


@router.post(
    "/chat",
    response_model=CopilotChatResponse,
)
def copilot_chat(
    chat_data: CopilotChatRequest,
    db: Session = Depends(get_db),
):
    try:
        return chat_with_copilot(
            db=db,
            query=chat_data.query,
            top_k=chat_data.top_k,
        )
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except GroqError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI provider is temporarily unavailable.",
        ) from exc
