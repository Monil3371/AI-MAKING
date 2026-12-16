import logging
from datetime import datetime, timezone
from typing import Any

import stripe
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models import User
from app.models.billing import StripeWebhookEvent, Subscription
from app.schemas.billing import (
    CheckoutRequest, CheckoutResponse, PlanItem, PortalResponse, SubscriptionResponse,
)
from app.services.billing import PLAN_CATALOG, active_plan

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/billing", tags=["billing"])


def _stripe_ready() -> None:
    if not settings.stripe_secret_key:
        raise HTTPException(status_code=503, detail="Payments are not configured yet.")
    stripe.api_key = settings.stripe_secret_key


@router.get("/plans", response_model=list[PlanItem])
def list_plans():
    return [
        {"plan_key": key, "name": value["name"], "daily_credits": value["daily_credits"],
         "billing_interval": "month" if key != "free" else "none",
         "available": key == "free" or bool(value["price_id"])}
        for key, value in PLAN_CATALOG.items()
    ]


@router.get("/me", response_model=SubscriptionResponse)
def get_my_subscription(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plan_key, credits = active_plan(db, user.id)
    subscription = db.query(Subscription).filter(Subscription.user_id == user.id).first()
    return {
        "plan_key": plan_key,
        "status": subscription.status if subscription else "inactive",
        "daily_credits": credits,
        "current_period_end": subscription.current_period_end if subscription else None,
        "cancel_at_period_end": subscription.cancel_at_period_end if subscription else False,
    }


@router.post("/checkout", response_model=CheckoutResponse)
def create_checkout(payload: CheckoutRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _stripe_ready()
    plan = PLAN_CATALOG.get(payload.plan_key)
    if payload.plan_key == "free" or plan is None:
        raise HTTPException(status_code=400, detail="Choose a paid plan.")
    if not plan["price_id"]:
        raise HTTPException(status_code=503, detail="This plan is not configured for checkout.")
    subscription = db.query(Subscription).filter(Subscription.user_id == user.id).first()
    customer_id = subscription.stripe_customer_id if subscription else None
    if not customer_id:
        customer = stripe.Customer.create(email=user.email, metadata={"user_id": str(user.id)})
        customer_id = customer.id
        if subscription is None:
            subscription = Subscription(user_id=user.id, plan_key="free", status="inactive", stripe_customer_id=customer_id)
            db.add(subscription)
        else:
            subscription.stripe_customer_id = customer_id
        db.commit()
    base_url = settings.frontend_base_url.rstrip("/")
    session = stripe.checkout.Session.create(
        mode="subscription",
        customer=customer_id,
        line_items=[{"price": plan["price_id"], "quantity": 1}],
        success_url=base_url + "/?billing=success",
        cancel_url=base_url + "/?billing=cancelled",
        client_reference_id=str(user.id),
        metadata={"user_id": str(user.id), "plan_key": payload.plan_key},
        subscription_data={"metadata": {"user_id": str(user.id), "plan_key": payload.plan_key}},
    )
    return {"checkout_url": session.url}


@router.post("/portal", response_model=PortalResponse)
def create_portal(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _stripe_ready()
    subscription = db.query(Subscription).filter(Subscription.user_id == user.id).first()
    if not subscription or not subscription.stripe_customer_id:
        raise HTTPException(status_code=404, detail="No billing customer is associated with this account.")
    session = stripe.billing_portal.Session.create(
        customer=subscription.stripe_customer_id,
        return_url=settings.frontend_base_url.rstrip("/") + "/",
    )
    return {"portal_url": session.url}


def _period_end(value: Any):
    if value is None:
        return None
    return datetime.fromtimestamp(int(value), tz=timezone.utc)


def _subscription_plan_key(obj: Any, metadata: dict) -> str:
    """Resolve the active Stripe price first so portal plan changes take effect."""
    items = (obj.get("items") or {}).get("data") or []
    for item in items:
        price = item.get("price") or {}
        price_id = price.get("id")
        if price_id and price_id == settings.stripe_pro_price_id:
            return "pro"
        if price_id and price_id == settings.stripe_premium_price_id:
            return "premium"
    return metadata.get("plan_key", "free")


@router.post("/webhook", include_in_schema=False)
async def stripe_webhook(request: Request, stripe_signature: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not settings.stripe_webhook_secret:
        raise HTTPException(status_code=503, detail="Payment webhooks are not configured.")
    if not stripe_signature:
        raise HTTPException(status_code=400, detail="Missing Stripe signature.")
    body = await request.body()
    try:
        event = stripe.Webhook.construct_event(body, stripe_signature, settings.stripe_webhook_secret)
    except (ValueError, stripe.error.SignatureVerificationError):
        raise HTTPException(status_code=400, detail="Invalid webhook signature.")
    event_id = event["id"]
    if db.query(StripeWebhookEvent).filter(StripeWebhookEvent.event_id == event_id).first():
        return {"received": True, "duplicate": True}
    event_type = event["type"]
    obj = event["data"]["object"]
    try:
        if event_type in {"checkout.session.completed", "customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"}:
            metadata = obj.get("metadata") or {}
            user_id = metadata.get("user_id") or (obj.get("client_reference_id") if event_type == "checkout.session.completed" else None)
            customer_id = obj.get("customer")
            subscription_id = obj.get("subscription") if event_type == "checkout.session.completed" else obj.get("id")
            existing = db.query(Subscription).filter(Subscription.stripe_customer_id == customer_id).first() if customer_id else None
            if user_id and existing is None:
                existing = db.query(Subscription).filter(Subscription.user_id == int(user_id)).first()
            if existing is not None:
                if customer_id:
                    existing.stripe_customer_id = customer_id
                if subscription_id:
                    existing.stripe_subscription_id = subscription_id
                if event_type == "checkout.session.completed":
                    existing.plan_key = metadata.get("plan_key", existing.plan_key)
                    existing.status = "active"
                else:
                    existing.plan_key = _subscription_plan_key(obj, metadata)
                    existing.status = obj.get("status", "inactive")
                    existing.current_period_end = _period_end(obj.get("current_period_end"))
                    existing.cancel_at_period_end = bool(obj.get("cancel_at_period_end", False))
                if event_type == "customer.subscription.deleted":
                    existing.status = "canceled"
        elif event_type in {"invoice.payment_failed", "invoice.paid"}:
            customer_id = obj.get("customer")
            existing = db.query(Subscription).filter(Subscription.stripe_customer_id == customer_id).first()
            if existing:
                existing.status = "past_due" if event_type == "invoice.payment_failed" else "active"
        db.add(StripeWebhookEvent(event_id=event_id, event_type=event_type))
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Stripe webhook processing failed for event %s", event_id)
        raise HTTPException(status_code=500, detail="Webhook processing failed.")
    return {"received": True}
