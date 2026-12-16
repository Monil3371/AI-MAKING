import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("JWT_SECRET_KEY", "test-only-secret-key-for-automated-tests")

from app.api import ai as ai_api
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import User


@pytest.fixture
def ai_context(monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    factory = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=test_engine)

    def override_db():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as client:
        yield client, factory
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def account(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "ai-test@example.com", "password": "testpassword123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "ai-test@example.com", "password": "testpassword123"},
    )
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def usage(client, headers):
    return client.get("/api/v1/usage/me", headers=headers).json()


def test_chat_success_charges_one_credit(ai_context, monkeypatch):
    client, _ = ai_context
    headers = account(client)
    monkeypatch.setattr(
        ai_api, "create_chat_completion", lambda messages: ("Hello there!", "test-model")
    )

    response = client.post(
        "/api/v1/ai/chat/completions",
        headers=headers,
        json={"messages": [{"role": "user", "content": "Hello"}]},
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Hello there!"
    assert response.json()["credits_used"] == 1
    assert usage(client, headers)["credits_used"] == 1


def test_chat_provider_failure_does_not_charge(ai_context, monkeypatch):
    from fastapi import HTTPException

    client, _ = ai_context
    headers = account(client)

    def fail(_messages):
        raise HTTPException(status_code=502, detail="provider failed")

    monkeypatch.setattr(ai_api, "create_chat_completion", fail)
    response = client.post(
        "/api/v1/ai/chat/completions",
        headers=headers,
        json={"messages": [{"role": "user", "content": "Hello"}]},
    )

    assert response.status_code == 502
    assert usage(client, headers)["credits_used"] == 0


def test_image_success_charges_ten_credits(ai_context, monkeypatch):
    client, _ = ai_context
    headers = account(client)
    monkeypatch.setattr(
        ai_api,
        "create_image",
        lambda prompt: ([{"url": "https://images.example.test/result.png"}], "test-image"),
    )

    response = client.post(
        "/api/v1/ai/images/generations",
        headers=headers,
        json={"prompt": "A small red house in a green field"},
    )

    assert response.status_code == 200
    assert response.json()["credits_used"] == 10
    assert usage(client, headers)["credits_used"] == 10


def test_chat_rejects_when_daily_credits_are_exhausted(ai_context, monkeypatch):
    from app.services.usage import record_usage

    client, factory = ai_context
    headers = account(client)
    with factory() as db:
        user = db.query(User).filter_by(email="ai-test@example.com").one()
        for _ in range(10):
            record_usage(db, user.id, "image_generation")

    called = {"value": False}

    def should_not_call(_messages):
        called["value"] = True
        return "No", "test-model"

    monkeypatch.setattr(ai_api, "create_chat_completion", should_not_call)
    response = client.post(
        "/api/v1/ai/chat/completions",
        headers=headers,
        json={"messages": [{"role": "user", "content": "Hello"}]},
    )

    assert response.status_code == 429
    assert called["value"] is False


def test_ai_routes_require_authentication(ai_context):
    client, _ = ai_context
    response = client.post(
        "/api/v1/ai/chat/completions",
        json={"messages": [{"role": "user", "content": "Hello"}]},
    )
    assert response.status_code == 401
