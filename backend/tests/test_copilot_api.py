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


@patch("app.api.v1.copilot.chat_with_copilot")
def test_copilot_successful_chat(mock_chat, client):
    mock_chat.return_value = {
        "query": "Why is the motor overheating?",
        "answer": "Check the motor cooling system.",
        "grounded": True,
        "sources": [
            {
                "document_id": 1,
                "title": "Motor Maintenance Manual",
                "chunk_index": 0,
            }
        ],
    }

    response = client.post(
        "/api/v1/copilot/chat",
        json={"query": "Why is the motor overheating?"},
    )

    assert response.status_code == 200
    assert response.json()["grounded"] is True
    assert response.json()["answer"] == "Check the motor cooling system."
    assert len(response.json()["sources"]) == 1
    mock_chat.assert_called_once()


@patch("app.api.v1.copilot.chat_with_copilot")
def test_copilot_without_evidence(mock_chat, client):
    mock_chat.return_value = {
        "query": "Why is the motor overheating?",
        "answer": "No relevant information found.",
        "grounded": False,
        "sources": [],
    }

    response = client.post(
        "/api/v1/copilot/chat",
        json={"query": "Why is the motor overheating?"},
    )

    assert response.status_code == 200
    assert response.json()["grounded"] is False
    assert response.json()["sources"] == []


@patch(
    "app.api.v1.copilot.chat_with_copilot",
    side_effect=RuntimeError("Groq API key is not configured."),
)
def test_copilot_missing_api_key_returns_503(mock_chat, client):
    response = client.post(
        "/api/v1/copilot/chat",
        json={"query": "Why is the motor overheating?"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Groq API key is not configured."


def test_copilot_invalid_query_returns_422(client):
    response = client.post(
        "/api/v1/copilot/chat",
        json={"query": "Hi"},
    )

    assert response.status_code == 422
