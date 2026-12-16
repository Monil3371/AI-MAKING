from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import User
from app.schemas.ai import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ImageGenerationRequest,
    ImageGenerationResponse,
)
from app.services.ai_provider import create_chat_completion, create_image
from app.services.usage import (
    DailyLimitExceeded,
    check_credit_availability,
    record_usage,
)

router = APIRouter(prefix="/ai", tags=["ai"])


def _ensure_credits(db: Session, user_id: int, operation: str) -> None:
    if not check_credit_availability(db, user_id, operation):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Daily credit limit exceeded.",
        )


def _record_success(db: Session, user_id: int, operation: str) -> int:
    try:
        record = record_usage(db, user_id, operation)
    except DailyLimitExceeded as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Daily credit limit exceeded.",
        ) from exc
    return record.credits_used


@router.post("/chat/completions", response_model=ChatCompletionResponse)
def chat_completion(
    payload: ChatCompletionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a chat response and charge credits only after provider success."""
    _ensure_credits(db, current_user.id, "chat")
    answer, model = create_chat_completion(
        [message.model_dump() for message in payload.messages]
    )
    credits = _record_success(db, current_user.id, "chat")
    return {"answer": answer, "model": model, "credits_used": credits}


@router.post("/images/generations", response_model=ImageGenerationResponse)
def generate_image(
    payload: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate an image and charge credits only after provider success."""
    _ensure_credits(db, current_user.id, "image_generation")
    images, model = create_image(payload.prompt)
    credits = _record_success(db, current_user.id, "image_generation")
    return {"images": images, "model": model, "credits_used": credits}
