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


def test_create_machine(client):
    response = client.post(
        "/api/v1/machines",
        json={
            "machine_code": "TEST-MCH-101",
            "name": "Test Motor",
            "machine_type": "Motor",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["machine_code"] == "TEST-MCH-101"
    assert data["status"] == "unknown"
    assert data["id"] is not None


def test_list_machines(client):
    client.post(
        "/api/v1/machines",
        json={
            "machine_code": "TEST-MCH-102",
            "name": "Motor One",
            "machine_type": "Motor",
        },
    )

    response = client.get("/api/v1/machines")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["machine_code"] == "TEST-MCH-102"


def test_get_machine_by_id(client):
    created = client.post(
        "/api/v1/machines",
        json={
            "machine_code": "TEST-MCH-103",
            "name": "Motor Two",
            "machine_type": "Motor",
        },
    )
    machine_id = created.json()["id"]

    response = client.get(f"/api/v1/machines/{machine_id}")

    assert response.status_code == 200
    assert response.json()["machine_code"] == "TEST-MCH-103"


def test_update_machine(client):
    created = client.post(
        "/api/v1/machines",
        json={
            "machine_code": "TEST-MCH-104",
            "name": "Old Motor Name",
            "machine_type": "Motor",
        },
    )
    machine_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/machines/{machine_id}",
        json={"name": "Updated Motor Name", "status": "healthy"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Motor Name"
    assert response.json()["status"] == "healthy"


def test_delete_machine(client):
    created = client.post(
        "/api/v1/machines",
        json={
            "machine_code": "TEST-MCH-105",
            "name": "Motor Three",
            "machine_type": "Motor",
        },
    )
    machine_id = created.json()["id"]

    response = client.delete(f"/api/v1/machines/{machine_id}")

    assert response.status_code == 204
    assert client.get(f"/api/v1/machines/{machine_id}").status_code == 404


def test_duplicate_machine_code_returns_409(client):
    payload = {
        "machine_code": "TEST-MCH-106",
        "name": "Duplicate Motor",
        "machine_type": "Motor",
    }

    assert client.post("/api/v1/machines", json=payload).status_code == 201
    response = client.post("/api/v1/machines", json=payload)

    assert response.status_code == 409


def test_missing_machine_returns_404(client):
    assert client.get("/api/v1/machines/9999").status_code == 404
    assert client.patch(
        "/api/v1/machines/9999",
        json={"name": "Unknown Motor"},
    ).status_code == 404
    assert client.delete("/api/v1/machines/9999").status_code == 404


def test_empty_update_returns_422(client):
    created = client.post(
        "/api/v1/machines",
        json={
            "machine_code": "TEST-MCH-107",
            "name": "Motor Four",
            "machine_type": "Motor",
        },
    )
    machine_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/machines/{machine_id}",
        json={},
    )

    assert response.status_code == 422