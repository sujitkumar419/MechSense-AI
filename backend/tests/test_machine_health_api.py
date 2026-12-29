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
            "machine_code": "TEST-HEALTH-001",
            "name": "Health Test Motor",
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


def test_machine_health_with_sensor_reading(client):
    machine_id = create_machine(client)

    created = client.post(
        "/api/v1/sensor-readings",
        json=sensor_payload(machine_id),
    )
    assert created.status_code == 201

    response = client.get(
        f"/api/v1/machines/{machine_id}/health"
    )

    assert response.status_code == 200

    data = response.json()
    assert data["machine"]["id"] == machine_id
    assert data["machine"]["status"] == "unknown"
    assert data["latest_sensor_reading"]["machine_id"] == machine_id
    assert data["latest_sensor_reading"]["product_type"] == "M"
    assert data["latest_prediction"] is None


def test_machine_health_without_readings_or_predictions(client):
    machine_id = create_machine(client)

    response = client.get(
        f"/api/v1/machines/{machine_id}/health"
    )

    assert response.status_code == 200

    data = response.json()
    assert data["machine"]["id"] == machine_id
    assert data["latest_sensor_reading"] is None
    assert data["latest_prediction"] is None


def test_machine_health_returns_404_for_missing_machine(client):
    response = client.get(
        "/api/v1/machines/9999/health"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Machine not found."
from app.models.prediction_history import PredictionHistory


def test_machine_health_includes_latest_prediction(client):
    machine_id = create_machine(client)

    db_generator = app.dependency_overrides[get_db]()
    db = next(db_generator)

    try:
        db.add(
            PredictionHistory(
                machine_id=machine_id,
                failure_probability=0.82,
                threshold=0.85,
                predicted_failure=False,
            )
        )
        db.commit()
    finally:
        db_generator.close()

    response = client.get(
        f"/api/v1/machines/{machine_id}/health"
    )

    assert response.status_code == 200
    prediction = response.json()["latest_prediction"]
    assert prediction["failure_probability"] == 0.82
    assert prediction["threshold"] == 0.85
    assert prediction["predicted_failure"] is False
    assert "created_at" in prediction