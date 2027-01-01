import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        with TestingSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_upload_invalid_pdf_returns_400(client):
    response = client.post(
        "/api/v1/knowledge/upload",
        data={"title": "Invalid document"},
        files={"file": ("document.pdf", b"not a PDF", "application/pdf")},
    )

    assert response.status_code == 400


def test_upload_empty_title_returns_400(client):
    response = client.post(
        "/api/v1/knowledge/upload",
        data={"title": "   "},
        files={"file": ("document.pdf", b"%PDF-valid", "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Document title cannot be empty."


def test_list_knowledge_documents(client):
    response = client.get("/api/v1/knowledge")

    assert response.status_code == 200
    assert response.json() == []


def test_get_missing_knowledge_document(client):
    response = client.get("/api/v1/knowledge/999")

    assert response.status_code == 404


@patch("app.api.v1.knowledge.search_knowledge")
def test_semantic_search(mock_search, client):
    mock_search.return_value = [
        {
            "document_id": 1,
            "title": "Motor Maintenance Manual",
            "chunk_index": 0,
            "content": "Check motor temperature and vibration.",
            "distance": 0.15,
        }
    ]

    response = client.post(
        "/api/v1/knowledge/search",
        json={
            "query": "motor temperature",
            "top_k": 5,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "motor temperature"
    assert len(data["results"]) == 1
    assert data["results"][0]["document_id"] == 1
    assert data["results"][0]["distance"] == 0.15
    mock_search.assert_called_once()

@patch("app.api.v1.knowledge.create_knowledge_document")
def test_upload_valid_pdf(mock_create, client):
    from datetime import datetime, timezone
    from types import SimpleNamespace

    mock_create.return_value = SimpleNamespace(
        id=1,
        title="Motor Maintenance Manual",
        original_filename="motor.pdf",
        content_type="application/pdf",
        file_size_bytes=100,
        status="processed",
        error_message=None,
        created_at=datetime.now(timezone.utc),
        processed_at=datetime.now(timezone.utc),
    )

    response = client.post(
        "/api/v1/knowledge/upload",
        data={"title": "Motor Maintenance Manual"},
        files={"file": ("motor.pdf", b"%PDF-valid-content", "application/pdf")},
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Motor Maintenance Manual"
    assert response.json()["status"] == "processed"
    mock_create.assert_called_once()
