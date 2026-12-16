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


@pytest.fixture
def saved_work_client(monkeypatch):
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


def account(client, email):
    client.post("/api/v1/auth/register", json={"email": email, "password": "testpassword123"})
    response = client.post("/api/v1/auth/login", json={"email": email, "password": "testpassword123"})
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def test_conversation_messages_persist_and_are_private(saved_work_client):
    client = saved_work_client
    owner = account(client, "chat-owner@example.com")
    other = account(client, "chat-other@example.com")
    created = client.post("/api/v1/conversations", headers=owner, json={"title": "New chat"})
    assert created.status_code == 201
    conversation_id = created.json()["conversation_id"]

    saved = client.post(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers=owner,
        json={"messages": [{"role": "user", "content": "Explain gravity"}, {"role": "assistant", "content": "Gravity is attraction."}]},
    )
    assert saved.status_code == 201
    detail = client.get(f"/api/v1/conversations/{conversation_id}", headers=owner)
    assert [m["role"] for m in detail.json()["messages"]] == ["user", "assistant"]
    assert detail.json()["title"] == "Explain gravity"
    assert client.get(f"/api/v1/conversations/{conversation_id}", headers=other).status_code == 404


def test_saved_notes_crud_and_owner_isolation(saved_work_client):
    client = saved_work_client
    owner = account(client, "note-owner@example.com")
    other = account(client, "note-other@example.com")
    created = client.post("/api/v1/notes", headers=owner, json={"title": "Biology", "note_type": "revision", "content": "Cell notes"})
    assert created.status_code == 201
    note_id = created.json()["note_id"]
    assert len(client.get("/api/v1/notes", headers=owner).json()) == 1
    assert client.get("/api/v1/notes", headers=other).json() == []
    assert client.delete(f"/api/v1/notes/{note_id}", headers=other).status_code == 404
    assert client.delete(f"/api/v1/notes/{note_id}", headers=owner).status_code == 204
    assert client.get("/api/v1/notes", headers=owner).json() == []
