from datetime import datetime, time, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import UsageRecord, User


OPERATION_COSTS = {
    "chat": 1,
    "document_analysis": 5,
    "image_generation": 10,
}


class DailyLimitExceeded(Exception):
    """Raised when an operation would exceed the user's daily allowance."""


def get_daily_usage(db: Session, user_id: int) -> dict:
    """Return the authenticated user's usage for the current UTC day."""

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
    daily_limit = settings.free_daily_credits

    return {
        "daily_limit": daily_limit,
        "credits_used": credits_used,
        "credits_remaining": max(daily_limit - credits_used, 0),
        "date": now.date().isoformat(),
    }


def check_credit_availability(
    db: Session,
    user_id: int,
    operation: str,
) -> bool:
    """Check whether the user can afford the requested operation."""

    cost = OPERATION_COSTS.get(operation)
    if cost is None:
        raise ValueError("Unsupported operation")

    return get_daily_usage(db, user_id)["credits_remaining"] >= cost


def record_usage(
    db: Session,
    user_id: int,
    operation: str,
) -> UsageRecord:
    """Record a successful operation after checking the daily allowance.

    The user-row lock serializes charging for the same user on databases
    that support SELECT FOR UPDATE (including PostgreSQL).
    Call this only after the corresponding AI operation succeeds.
    """

    cost = OPERATION_COSTS.get(operation)
    if cost is None:
        raise ValueError("Unsupported operation")

    user_exists = db.scalar(
        select(User.id).where(User.id == user_id).with_for_update()
    )
    if user_exists is None:
        raise ValueError("User not found")

    if not check_credit_availability(db, user_id, operation):
        raise DailyLimitExceeded("Daily credit limit exceeded")

    record = UsageRecord(
        user_id=user_id,
        operation=operation,
        credits_used=cost,
    )
    db.add(record)

    try:
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        raise

    return record
