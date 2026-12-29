import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.db.session import Base
from app.models import Machine, SensorReading, PredictionHistory


@pytest.fixture
def db_session():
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

    with TestingSessionLocal() as session:
        yield session

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_create_machine(db_session):
    machine = Machine(
        machine_code="TEST-MCH-001",
        name="Test Motor",
        machine_type="M",
    )

    db_session.add(machine)
    db_session.commit()
    db_session.refresh(machine)

    assert machine.id is not None
    assert machine.machine_code == "TEST-MCH-001"
    assert machine.status == "unknown"
    assert machine.created_at is not None


def test_create_sensor_reading(db_session):
    machine = Machine(
        machine_code="TEST-MCH-002",
        name="Test Motor",
        machine_type="M",
    )
    db_session.add(machine)
    db_session.flush()

    reading = SensorReading(
        machine_id=machine.id,
        machine_type="M",
        air_temperature=298.1,
        process_temperature=308.6,
        rotational_speed=1500,
        torque=40.2,
        tool_wear=10,
    )

    db_session.add(reading)
    db_session.commit()
    db_session.refresh(reading)

    assert reading.id is not None
    assert reading.machine_id == machine.id
    assert reading.recorded_at is not None


def test_create_prediction_history(db_session):
    machine = Machine(
        machine_code="TEST-MCH-003",
        name="Test Motor",
        machine_type="M",
    )
    db_session.add(machine)
    db_session.flush()

    prediction = PredictionHistory(
        machine_id=machine.id,
        sensor_reading_id=None,
        failure_probability=0.15,
        threshold=0.85,
        predicted_failure=False,
    )

    db_session.add(prediction)
    db_session.commit()
    db_session.refresh(prediction)

    assert prediction.id is not None
    assert prediction.machine_id == machine.id
    assert prediction.sensor_reading_id is None
    assert prediction.predicted_failure is False
    assert prediction.created_at is not None


def test_invalid_machine_foreign_key(db_session):
    reading = SensorReading(
        machine_id=9999,
        machine_type="M",
        air_temperature=298.1,
        process_temperature=308.6,
        rotational_speed=1500,
        torque=40.2,
        tool_wear=10,
    )

    db_session.add(reading)

    with pytest.raises(Exception):
        db_session.commit()