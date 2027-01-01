import pytest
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


@pytest.fixture
def machine_id(client):
    response = client.post(
        "/api/v1/machines",
        json={
            "machine_code": "TEST-MCH-001",
            "name": "Test Industrial Motor",
            "machine_type": "motor",
            "status": "healthy",
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def test_create_workflow(client, machine_id):
    response = client.post(
        "/api/v1/agents/workflows",
        json={
            "machine_id": machine_id,
            "workflow_type": "machine_health_review",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["machine_id"] == machine_id
    assert data["workflow_type"] == "machine_health_review"
    assert data["status"] == "completed"
    assert data["approval_status"] == "pending"
    assert data["result"]["risk_assessment"] == "unavailable"


def test_list_and_get_workflow(client, machine_id):
    create_response = client.post(
        "/api/v1/agents/workflows",
        json={"machine_id": machine_id},
    )
    workflow_id = create_response.json()["id"]

    list_response = client.get("/api/v1/agents/workflows")
    assert list_response.status_code == 200
    assert any(item["id"] == workflow_id for item in list_response.json())

    detail_response = client.get(
        f"/api/v1/agents/workflows/{workflow_id}"
    )
    assert detail_response.status_code == 200
    assert detail_response.json()["id"] == workflow_id


def test_approve_workflow(client, machine_id):
    create_response = client.post(
        "/api/v1/agents/workflows",
        json={"machine_id": machine_id},
    )
    workflow_id = create_response.json()["id"]

    response = client.post(
        f"/api/v1/agents/workflows/{workflow_id}/approval",
        json={
            "decision": "approved",
            "note": "Reviewed for testing.",
        },
    )

    assert response.status_code == 200
    assert response.json()["approval_status"] == "approved"
    assert response.json()["approval_note"] == "Reviewed for testing."
    assert response.json()["reviewed_at"] is not None


def test_reject_workflow(client, machine_id):
    create_response = client.post(
        "/api/v1/agents/workflows",
        json={"machine_id": machine_id},
    )
    workflow_id = create_response.json()["id"]

    response = client.post(
        f"/api/v1/agents/workflows/{workflow_id}/approval",
        json={"decision": "rejected"},
    )

    assert response.status_code == 200
    assert response.json()["approval_status"] == "rejected"


def test_prevent_duplicate_approval(client, machine_id):
    create_response = client.post(
        "/api/v1/agents/workflows",
        json={"machine_id": machine_id},
    )
    workflow_id = create_response.json()["id"]

    first_response = client.post(
        f"/api/v1/agents/workflows/{workflow_id}/approval",
        json={"decision": "approved"},
    )
    second_response = client.post(
        f"/api/v1/agents/workflows/{workflow_id}/approval",
        json={"decision": "rejected"},
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409


def test_workflow_returns_404_for_missing_machine(client):
    response = client.post(
        "/api/v1/agents/workflows",
        json={"machine_id": 999999},
    )

    assert response.status_code == 404


def test_workflow_returns_404_for_missing_workflow(client):
    response = client.get("/api/v1/agents/workflows/999999")
    assert response.status_code == 404


def test_approval_returns_404_for_missing_workflow(client):
    response = client.post(
        "/api/v1/agents/workflows/999999/approval",
        json={"decision": "approved"},
    )

    assert response.status_code == 404
