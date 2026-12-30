from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import Base, get_db
from app.main import app
from app.models.sensor_reading import SensorReading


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


def create_machine(client, code="TEST-METRICS-001"):
    response = client.post(
        "/api/v1/machines",
        json={
            "machine_code": code,
            "name": "Metrics Test Motor",
            "machine_type": "Motor",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def sensor_payload(machine_id, air=298.5, process=308.5,
                   speed=1500, torque=40, wear=10):
    return {
        "machine_id": machine_id,
        "product_type": "M",
        "air_temperature": air,
        "process_temperature": process,
        "rotational_speed": speed,
        "torque": torque,
        "tool_wear": wear,
    }


def test_machine_metrics_aggregates_sensor_readings(client):
    machine_id = create_machine(client)

    first = client.post(
        "/api/v1/sensor-readings",
        json=sensor_payload(machine_id),
    )
    second = client.post(
        "/api/v1/sensor-readings",
        json=sensor_payload(
            machine_id,
            air=300.5,
            process=310.5,
            speed=1700,
            torque=60,
            wear=30,
        ),
    )

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.get(
        f"/api/v1/machines/{machine_id}/metrics"
    )

    assert response.status_code == 200
    data = response.json()

    assert data["machine_id"] == machine_id
    assert data["reading_count"] == 2

    assert data["air_temperature"] == {
        "average": 299.5, "minimum": 298.5, "maximum": 300.5
    }
    assert data["process_temperature"] == {
        "average": 309.5, "minimum": 308.5, "maximum": 310.5
    }
    assert data["rotational_speed"] == {
        "average": 1600.0, "minimum": 1500.0, "maximum": 1700.0
    }
    assert data["torque"] == {
        "average": 50.0, "minimum": 40.0, "maximum": 60.0
    }
    assert data["tool_wear"] == {
        "average": 20.0, "minimum": 10.0, "maximum": 30.0
    }
    assert data["period_start"] is not None
    assert data["period_end"] is not None


def test_machine_metrics_without_readings_returns_null_values(client):
    machine_id = create_machine(client)

    response = client.get(
        f"/api/v1/machines/{machine_id}/metrics"
    )

    assert response.status_code == 200
    data = response.json()

    assert data["reading_count"] == 0
    assert data["period_start"] is None
    assert data["period_end"] is None

    for metric in (
        "air_temperature",
        "process_temperature",
        "rotational_speed",
        "torque",
        "tool_wear",
    ):
        assert data[metric] == {
            "average": None,
            "minimum": None,
            "maximum": None,
        }


def test_machine_metrics_rejects_invalid_time_range(client):
    machine_id = create_machine(client)

    start = datetime.now(timezone.utc)
    end = start - timedelta(hours=1)

    response = client.get(
        f"/api/v1/machines/{machine_id}/metrics",
        params={
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
        },
    )

    assert response.status_code == 422


def test_machine_metrics_returns_404_for_missing_machine(client):
    response = client.get("/api/v1/machines/999999/metrics")

    assert response.status_code == 404

def test_machine_metrics_filters_readings_by_time_range(client):
    machine_id = create_machine(client)
    db_generator = app.dependency_overrides[get_db]()
    db = next(db_generator)

    try:
        base_time = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)

        readings = [
            SensorReading(
                machine_id=machine_id,
                machine_type="M",
                air_temperature=290.0,
                process_temperature=300.0,
                rotational_speed=1400.0,
                torque=30.0,
                tool_wear=5.0,
                recorded_at=base_time - timedelta(hours=2),
            ),
            SensorReading(
                machine_id=machine_id,
                machine_type="M",
                air_temperature=300.0,
                process_temperature=310.0,
                rotational_speed=1500.0,
                torque=40.0,
                tool_wear=10.0,
                recorded_at=base_time,
            ),
            SensorReading(
                machine_id=machine_id,
                machine_type="M",
                air_temperature=310.0,
                process_temperature=320.0,
                rotational_speed=1600.0,
                torque=50.0,
                tool_wear=15.0,
                recorded_at=base_time + timedelta(hours=2),
            ),
        ]

        db.add_all(readings)
        db.commit()
    finally:
        db_generator.close()

    response = client.get(
        f"/api/v1/machines/{machine_id}/metrics",
        params={
            "start_time": (base_time - timedelta(hours=1)).isoformat(),
            "end_time": (base_time + timedelta(hours=1)).isoformat(),
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["reading_count"] == 1
    assert data["air_temperature"] == {
        "average": 300.0,
        "minimum": 300.0,
        "maximum": 300.0,
    }
    assert data["torque"] == {
        "average": 40.0,
        "minimum": 40.0,
        "maximum": 40.0,
    }
def test_machine_metrics_rejects_mixed_timezone_information(client):
    machine_id = create_machine(client)

    response = client.get(
        f"/api/v1/machines/{machine_id}/metrics",
        params={
            "start_time": "2026-12-29T10:00:00+05:30",
            "end_time": "2026-12-29T11:00:00",
        },
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "start_time and end_time must use compatible timezone information."
    )
