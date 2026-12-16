from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.billing import Subscription


PLAN_CATALOG = {
    "free": {"name": "Free", "daily_credits": settings.free_daily_credits, "price_id": None},
    "pro": {"name": "Pro", "daily_credits": settings.pro_daily_credits, "price_id": settings.stripe_pro_price_id},
    "premium": {"name": "Premium", "daily_credits": settings.premium_daily_credits, "price_id": settings.stripe_premium_price_id},
}


def active_plan(db: Session, user_id: int) -> tuple[str, int]:
    subscription = db.query(Subscription).filter(Subscription.user_id == user_id).first()
    if subscription is None or subscription.status not in {"active", "trialing"}:
        return "free", PLAN_CATALOG["free"]["daily_credits"]
    plan = PLAN_CATALOG.get(subscription.plan_key)
    if plan is None:
        return "free", PLAN_CATALOG["free"]["daily_credits"]
    if subscription.current_period_end:
        period_end = subscription.current_period_end
        if period_end.tzinfo is None:
            period_end = period_end.replace(tzinfo=timezone.utc)
        else:
            period_end = period_end.astimezone(timezone.utc)
        if period_end < datetime.now(timezone.utc):
            return "free", PLAN_CATALOG["free"]["daily_credits"]
    return subscription.plan_key, plan["daily_credits"]
