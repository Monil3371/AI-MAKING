from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import UsageRecord, User
from app.schemas.usage import (
    UsageHistoryResponse,
    UsageRecordResponse,
    UsageResponse,
)
from app.services.usage import get_daily_usage


router = APIRouter(prefix="/usage", tags=["usage"])


@router.get("/me", response_model=UsageResponse)
def get_my_usage(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return today's credit usage for the authenticated user."""

    return get_daily_usage(db=db, user_id=current_user.id)


@router.get("/me/history", response_model=UsageHistoryResponse)
def get_my_usage_history(
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return recent usage records belonging only to the authenticated user."""

    records = db.scalars(
        select(UsageRecord)
        .where(UsageRecord.user_id == current_user.id)
        .order_by(UsageRecord.created_at.desc(), UsageRecord.id.desc())
        .limit(limit)
    ).all()

    return {
        "items": records,
        "limit": limit,
        "count": len(records),
    }
