from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UsageResponse(BaseModel):
    """Daily credit usage for the authenticated user."""

    daily_limit: int
    credits_used: int
    credits_remaining: int
    date: str


class UsageRecordResponse(BaseModel):
    """One entry from the authenticated user's usage ledger."""

    id: int
    operation: str
    credits_used: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UsageHistoryResponse(BaseModel):
    """A page of recent usage records."""

    items: list[UsageRecordResponse]
    limit: int
    count: int
