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


def create_machine(client):
    response = client.post(
        "/api/v1/machines",
        json={
            "machine_code": "TEST-SENSOR-001",
            "name": "Sensor Test Motor",
            "machine_type": "Motor",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def sensor_payload(machine_id):
    return {
        "machine_id": machine_id,
        "product_type": "M",
        "air_temperature": 298.5,
        "process_temperature": 308.5,
        "rotational_speed": 1500,
        "torque": 40,
        "tool_wear": 10,
    }


def test_create_sensor_reading(client):
    machine_id = create_machine(client)

    response = client.post(
        "/api/v1/sensor-readings",
        json=sensor_payload(machine_id),
    )

    assert response.status_code == 201
    data = response.json()
    assert data["machine_id"] == machine_id
    assert data["product_type"] == "M"
    assert data["air_temperature"] == 298.5
    assert "recorded_at" in data


def test_get_sensor_reading_by_id(client):
    machine_id = create_machine(client)
    created = client.post(
        "/api/v1/sensor-readings",
        json=sensor_payload(machine_id),
    )
    reading_id = created.json()["id"]

    response = client.get(f"/api/v1/sensor-readings/{reading_id}")

    assert response.status_code == 200
    assert response.json()["id"] == reading_id
    assert response.json()["product_type"] == "M"


def test_list_machine_sensor_readings(client):
    machine_id = create_machine(client)

    for _ in range(3):
        response = client.post(
            "/api/v1/sensor-readings",
            json=sensor_payload(machine_id),
        )
        assert response.status_code == 201

    response = client.get(
        f"/api/v1/machines/{machine_id}/sensor-readings"
    )

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_sensor_reading_pagination(client):
    machine_id = create_machine(client)

    for _ in range(3):
        client.post(
            "/api/v1/sensor-readings",
            json=sensor_payload(machine_id),
        )

    response = client.get(
        f"/api/v1/machines/{machine_id}/sensor-readings?skip=1&limit=1"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_missing_machine_returns_404(client):
    response = client.post(
        "/api/v1/sensor-readings",
        json=sensor_payload(9999),
    )
    assert response.status_code == 404

    response = client.get(
        "/api/v1/machines/9999/sensor-readings"
    )
    assert response.status_code == 404


def test_missing_sensor_reading_returns_404(client):
    response = client.get("/api/v1/sensor-readings/9999")
    assert response.status_code == 404


def test_invalid_sensor_reading_returns_422(client):
    machine_id = create_machine(client)
    payload = sensor_payload(machine_id)
    payload["product_type"] = "INVALID"

    response = client.post(
        "/api/v1/sensor-readings",
        json=payload,
    )

    assert response.status_code == 422

def test_sensor_reading_creation_broadcasts_websocket_event(client):
    machine_id = create_machine(client)

    with client.websocket_connect("/api/v1/ws/monitoring") as websocket:
        response = client.post(
            "/api/v1/sensor-readings",
            json=sensor_payload(machine_id),
        )

        assert response.status_code == 201

        event = websocket.receive_json()

        assert event["event"] == "sensor_reading_created"
        assert event["data"]["machine_id"] == machine_id
        assert event["data"]["product_type"] == "M"
        assert event["data"]["air_temperature"] == 298.5