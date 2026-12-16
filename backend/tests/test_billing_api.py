import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("JWT_SECRET_KEY", "test-only-secret-key-for-automated-tests")

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.core.config import settings


@pytest.fixture
def billing_client(monkeypatch):
    monkeypatch.setattr(settings, 'stripe_secret_key', None)
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)

    def override_db():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def auth_headers(client):
    client.post("/api/v1/auth/register", json={"email": "billing@example.com", "password": "testpassword123"})
    login = client.post("/api/v1/auth/login", json={"email": "billing@example.com", "password": "testpassword123"})
    return {"Authorization": "Bearer " + login.json()["access_token"]}


def test_plan_catalog_is_public_and_free_plan_available(billing_client):
    response = billing_client.get("/api/v1/billing/plans")
    assert response.status_code == 200
    plans = {item["plan_key"]: item for item in response.json()}
    assert plans["free"]["available"] is True
    assert plans["free"]["daily_credits"] == 100
    assert "pro" in plans and "premium" in plans


def test_subscription_endpoint_defaults_to_free(billing_client):
    headers = auth_headers(billing_client)
    response = billing_client.get("/api/v1/billing/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["plan_key"] == "free"
    assert response.json()["daily_credits"] == 100
    assert response.json()["status"] == "inactive"


def test_checkout_fails_safely_when_stripe_not_configured(billing_client):
    headers = auth_headers(billing_client)
    response = billing_client.post("/api/v1/billing/checkout", headers=headers, json={"plan_key": "pro"})
    assert response.status_code == 503


def test_webhook_rejects_missing_signature(billing_client, monkeypatch):
    monkeypatch.setattr(settings, "stripe_webhook_secret", "whsec_test_secret")
    response = billing_client.post("/api/v1/billing/webhook", content=b"{}")
    assert response.status_code == 400
