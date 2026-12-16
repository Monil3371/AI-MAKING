from datetime import datetime

from pydantic import BaseModel


class PlanItem(BaseModel):
    plan_key: str
    name: str
    daily_credits: int
    billing_interval: str
    available: bool


class CheckoutRequest(BaseModel):
    plan_key: str


class CheckoutResponse(BaseModel):
    checkout_url: str


class PortalResponse(BaseModel):
    portal_url: str


class SubscriptionResponse(BaseModel):
    plan_key: str
    status: str
    daily_credits: int
    current_period_end: datetime | None
    cancel_at_period_end: bool
