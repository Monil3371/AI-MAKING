import os
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("JWT_SECRET_KEY", "test-only-secret-key-for-automated-tests")

from app.api import documents as documents_api
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import Document, User


@pytest.fixture
def document_context(tmp_path, monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    factory = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=test_engine)
    monkeypatch.setattr("app.api.documents.settings.documents_storage_dir", str(tmp_path))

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


def create_account(client, email):
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "testpassword123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "testpassword123"},
    )
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def add_document(factory, email, public_id=None):
    public_id = public_id or str(uuid.uuid4())
    with factory() as db:
        user = db.query(User).filter_by(email=email).one()
        document = Document(
            public_id=public_id,
            user_id=user.id,
            filename="lecture.pdf",
            storage_key=public_id + ".pdf",
            size_bytes=100,
            status="processed",
            page_count=2,
            extracted_pages=[
                {"page_number": 1, "text": "Photosynthesis converts light energy into chemical energy."},
                {"page_number": 2, "text": "Chlorophyll absorbs light in the leaf."},
            ],
        )
        db.add(document)
        db.commit()
    return public_id


def test_document_routes_require_authentication(document_context):
    client, _ = document_context
    response = client.get("/api/v1/documents/" + str(uuid.uuid4()) + "/status")
    assert response.status_code == 401


def test_upload_rejects_invalid_pdf(document_context):
    client, _ = document_context
    headers = create_account(client, "upload@example.com")
    response = client.post(
        "/api/v1/documents",
        headers=headers,
        files={"file": ("fake.pdf", b"not a pdf", "application/pdf")},
    )
    assert response.status_code == 400
    assert "valid PDF" in response.json()["detail"]


def test_document_status_and_owner_isolation(document_context):
    client, factory = document_context
    owner_headers = create_account(client, "owner@example.com")
    other_headers = create_account(client, "other@example.com")
    document_id = add_document(factory, "owner@example.com")

    own_response = client.get(
        "/api/v1/documents/" + document_id + "/status", headers=owner_headers
    )
    other_response = client.get(
        "/api/v1/documents/" + document_id + "/status", headers=other_headers
    )

    assert own_response.status_code == 200
    assert own_response.json()["page_count"] == 2
    assert other_response.status_code == 404


def test_ask_document_returns_source_page_citations(document_context, monkeypatch):
    client, factory = document_context
    headers = create_account(client, "ask@example.com")
    document_id = add_document(factory, "ask@example.com")
    monkeypatch.setattr(
        documents_api,
        "create_chat_completion",
        lambda messages: ("Photosynthesis stores energy as chemical energy. [Page 1]", "mock-model"),
    )

    response = client.post(
        "/api/v1/documents/" + document_id + "/ask",
        headers=headers,
        json={"question": "What does photosynthesis convert?"},
    )

    assert response.status_code == 200
    assert response.json()["citations"] == [{"page_number": 1}]
    assert response.json()["credits_used"] == 5


def test_notes_generation_uses_selected_format(document_context, monkeypatch):
    client, factory = document_context
    headers = create_account(client, "notes@example.com")
    document_id = add_document(factory, "notes@example.com")
    monkeypatch.setattr(
        documents_api,
        "create_chat_completion",
        lambda messages: ("# Revision notes\n- Chlorophyll absorbs light. [Page 2]", "mock-model"),
    )

    response = client.post(
        "/api/v1/documents/" + document_id + "/notes",
        headers=headers,
        json={"note_type": "revision"},
    )

    assert response.status_code == 200
    assert "Revision notes" in response.json()["notes"]
    assert response.json()["citations"] == [{"page_number": 2}]


def test_provider_failure_does_not_charge_document_credits(document_context, monkeypatch):
    from fastapi import HTTPException

    client, factory = document_context
    headers = create_account(client, "provider-failure@example.com")
    document_id = add_document(factory, "provider-failure@example.com")

    def fail(_messages):
        raise HTTPException(status_code=502, detail="provider failed")

    monkeypatch.setattr(documents_api, "create_chat_completion", fail)
    response = client.post(
        "/api/v1/documents/" + document_id + "/ask",
        headers=headers,
        json={"question": "What is on page one?"},
    )
    usage = client.get("/api/v1/usage/me", headers=headers)

    assert response.status_code == 502
    assert usage.json()["credits_used"] == 0
