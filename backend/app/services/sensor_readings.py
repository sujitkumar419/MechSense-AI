from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.machine import Machine
from app.models.sensor_reading import SensorReading
from app.schemas.sensor_reading import SensorReadingCreate


def create_sensor_reading(
    db: Session,
    reading_data: SensorReadingCreate,
) -> SensorReading:
    machine = db.get(Machine, reading_data.machine_id)

    if machine is None:
        raise ValueError("Machine not found.")

    reading = SensorReading(
        machine_id=reading_data.machine_id,
        machine_type=reading_data.product_type,
        air_temperature=reading_data.air_temperature,
        process_temperature=reading_data.process_temperature,
        rotational_speed=reading_data.rotational_speed,
        torque=reading_data.torque,
        tool_wear=reading_data.tool_wear,
    )

    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading


def get_sensor_reading(
    db: Session,
    reading_id: int,
) -> SensorReading | None:
    return db.get(SensorReading, reading_id)


def get_machine_sensor_readings(
    db: Session,
    machine_id: int,
    skip: int = 0,
    limit: int = 100,
) -> list[SensorReading]:
    statement = (
        select(SensorReading)
        .where(SensorReading.machine_id == machine_id)
        .order_by(SensorReading.recorded_at.desc(), SensorReading.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(statement).all())