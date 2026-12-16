from datetime import datetime, time, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import UsageRecord, User
from app.services.billing import active_plan


OPERATION_COSTS = {
    "chat": 1,
    "document_analysis": 5,
    "image_generation": 10,
}


class DailyLimitExceeded(Exception):
    """Raised when an operation would exceed the user's daily allowance."""


def get_daily_usage(db: Session, user_id: int) -> dict:
    """Return today's usage and the allowance of the user's active plan."""
    now = datetime.now(timezone.utc)
    start_of_day = datetime.combine(now.date(), time.min, tzinfo=timezone.utc)
    end_of_day = start_of_day + timedelta(days=1)

    credits_used = db.scalar(
        select(func.coalesce(func.sum(UsageRecord.credits_used), 0)).where(
            UsageRecord.user_id == user_id,
            UsageRecord.created_at >= start_of_day,
            UsageRecord.created_at < end_of_day,
        )
    )
    credits_used = int(credits_used or 0)
    _, daily_limit = active_plan(db, user_id)

    return {
        "daily_limit": daily_limit,
        "credits_used": credits_used,
        "credits_remaining": max(daily_limit - credits_used, 0),
        "date": now.date().isoformat(),
    }


def check_credit_availability(db: Session, user_id: int, operation: str) -> bool:
    cost = OPERATION_COSTS.get(operation)
    if cost is None:
        raise ValueError("Unsupported operation")
    return get_daily_usage(db, user_id)["credits_remaining"] >= cost


def record_usage(db: Session, user_id: int, operation: str) -> UsageRecord:
    """Record successful usage after rechecking the user's plan allowance."""
    cost = OPERATION_COSTS.get(operation)
    if cost is None:
        raise ValueError("Unsupported operation")

    user_exists = db.scalar(select(User.id).where(User.id == user_id).with_for_update())
    if user_exists is None:
        raise ValueError("User not found")
    if not check_credit_availability(db, user_id, operation):
        raise DailyLimitExceeded("Daily credit limit exceeded")

    record = UsageRecord(user_id=user_id, operation=operation, credits_used=cost)
    db.add(record)
    try:
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        raise
    return record
