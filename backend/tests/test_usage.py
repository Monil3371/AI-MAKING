import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault(
    "JWT_SECRET_KEY",
    "test-only-secret-key-for-automated-tests",
)

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import User
from app.services.usage import (
    DailyLimitExceeded,
    check_credit_availability,
    record_usage,
)


@pytest.fixture
def test_context():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, testing_session

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def create_account(client, email):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "testpassword123"},
    )
    assert response.status_code == 201
    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "testpassword123"},
    )
    assert login.status_code == 200
    return login.json()["access_token"]


def auth_header(token):
    return {"Authorization": "Bearer " + token}


def test_usage_endpoint_requires_authentication(test_context):
    client, _ = test_context
    response = client.get("/api/v1/usage/me")
    assert response.status_code == 401


def test_new_user_starts_with_full_daily_allowance(test_context):
    client, _ = test_context
    token = create_account(client, "first@example.com")

    response = client.get("/api/v1/usage/me", headers=auth_header(token))

    assert response.status_code == 200
    assert response.json()["daily_limit"] == 100
    assert response.json()["credits_used"] == 0
    assert response.json()["credits_remaining"] == 100


def test_usage_reflects_successful_operations(test_context):
    client, session_factory = test_context
    token = create_account(client, "usage@example.com")

    with session_factory() as db:
        user_id = db.query(User).filter_by(email="usage@example.com").one().id
        record_usage(db, user_id, "chat")
        record_usage(db, user_id, "document_analysis")
        record_usage(db, user_id, "image_generation")

    response = client.get("/api/v1/usage/me", headers=auth_header(token))

    assert response.status_code == 200
    assert response.json()["credits_used"] == 16
    assert response.json()["credits_remaining"] == 84


def test_users_cannot_see_each_others_usage(test_context):
    client, session_factory = test_context
    first_token = create_account(client, "one@example.com")
    second_token = create_account(client, "two@example.com")

    with session_factory() as db:
        first_user_id = db.query(User).filter_by(email="one@example.com").one().id
        record_usage(db, first_user_id, "image_generation")

    second_response = client.get(
        "/api/v1/usage/me",
        headers=auth_header(second_token),
    )
    assert second_response.status_code == 200
    assert second_response.json()["credits_used"] == 0

    first_response = client.get(
        "/api/v1/usage/me",
        headers=auth_header(first_token),
    )
    assert first_response.json()["credits_used"] == 10


def test_daily_limit_blocks_additional_usage(test_context):
    client, session_factory = test_context
    token = create_account(client, "limit@example.com")

    with session_factory() as db:
        user_id = db.query(User).filter_by(email="limit@example.com").one().id
        for _ in range(10):
            record_usage(db, user_id, "image_generation")

        assert check_credit_availability(db, user_id, "chat") is False
        with pytest.raises(DailyLimitExceeded):
            record_usage(db, user_id, "chat")

    response = client.get("/api/v1/usage/me", headers=auth_header(token))
    assert response.json()["credits_used"] == 100
    assert response.json()["credits_remaining"] == 0


def test_unknown_operation_is_rejected(test_context):
    client, session_factory = test_context
    create_account(client, "unknown@example.com")

    with session_factory() as db:
        user_id = db.query(User).filter_by(email="unknown@example.com").one().id
        with pytest.raises(ValueError, match="Unsupported operation"):
            record_usage(db, user_id, "unknown_operation")


def test_usage_history_is_limited_to_the_authenticated_user(test_context):
    client, session_factory = test_context
    first_token = create_account(client, "history-one@example.com")
    second_token = create_account(client, "history-two@example.com")

    with session_factory() as db:
        first_user_id = db.query(User).filter_by(email="history-one@example.com").one().id
        record_usage(db, first_user_id, "chat")
        record_usage(db, first_user_id, "document_analysis")

    response = client.get(
        "/api/v1/usage/me/history?limit=1",
        headers=auth_header(first_token),
    )
    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert len(response.json()["items"]) == 1

    other_response = client.get(
        "/api/v1/usage/me/history",
        headers=auth_header(second_token),
    )
    assert other_response.status_code == 200
    assert other_response.json()["count"] == 0


def test_usage_history_rejects_invalid_limit(test_context):
    client, _ = test_context
    token = create_account(client, "history-limit@example.com")

    response = client.get(
        "/api/v1/usage/me/history?limit=500",
        headers=auth_header(token),
    )
    assert response.status_code == 422
