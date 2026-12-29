from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.machine import Machine
from app.models.sensor_reading import SensorReading
from app.models.prediction_history import PredictionHistory
from app.schemas.machine_health import MachineHealthResponse


def get_machine_health(
    db: Session,
    machine_id: int,
) -> MachineHealthResponse | None:
    machine = db.get(Machine, machine_id)

    if machine is None:
        return None

    latest_sensor_reading = db.scalars(
        select(SensorReading)
        .where(SensorReading.machine_id == machine_id)
        .order_by(
            SensorReading.recorded_at.desc(),
            SensorReading.id.desc(),
        )
        .limit(1)
    ).first()

    latest_prediction = db.scalars(
        select(PredictionHistory)
        .where(PredictionHistory.machine_id == machine_id)
        .order_by(
            PredictionHistory.created_at.desc(),
            PredictionHistory.id.desc(),
        )
        .limit(1)
    ).first()

    return MachineHealthResponse(
        machine=machine,
        latest_sensor_reading=latest_sensor_reading,
        latest_prediction=latest_prediction,
    )