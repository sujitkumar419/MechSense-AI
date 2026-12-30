from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.machine import Machine
from app.models.sensor_reading import SensorReading
from app.schemas.machine_metrics import (
    MachineMetricsResponse,
    MetricSummary,
)


def get_machine_metrics(
    db: Session,
    machine_id: int,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
) -> MachineMetricsResponse | None:
    machine = db.get(Machine, machine_id)

    if machine is None:
        return None

    filters = [SensorReading.machine_id == machine_id]

    if start_time is not None:
        filters.append(SensorReading.recorded_at >= start_time)

    if end_time is not None:
        filters.append(SensorReading.recorded_at <= end_time)

    statement = select(
        func.count(SensorReading.id).label("reading_count"),
        func.min(SensorReading.recorded_at).label("period_start"),
        func.max(SensorReading.recorded_at).label("period_end"),

        func.avg(SensorReading.air_temperature).label("air_avg"),
        func.min(SensorReading.air_temperature).label("air_min"),
        func.max(SensorReading.air_temperature).label("air_max"),

        func.avg(SensorReading.process_temperature).label("process_avg"),
        func.min(SensorReading.process_temperature).label("process_min"),
        func.max(SensorReading.process_temperature).label("process_max"),

        func.avg(SensorReading.rotational_speed).label("speed_avg"),
        func.min(SensorReading.rotational_speed).label("speed_min"),
        func.max(SensorReading.rotational_speed).label("speed_max"),

        func.avg(SensorReading.torque).label("torque_avg"),
        func.min(SensorReading.torque).label("torque_min"),
        func.max(SensorReading.torque).label("torque_max"),

        func.avg(SensorReading.tool_wear).label("wear_avg"),
        func.min(SensorReading.tool_wear).label("wear_min"),
        func.max(SensorReading.tool_wear).label("wear_max"),
    ).where(*filters)

    result = db.execute(statement).one()

    return MachineMetricsResponse(
        machine_id=machine_id,
        reading_count=result.reading_count,
        period_start=result.period_start,
        period_end=result.period_end,
        air_temperature=MetricSummary(
            average=result.air_avg,
            minimum=result.air_min,
            maximum=result.air_max,
        ),
        process_temperature=MetricSummary(
            average=result.process_avg,
            minimum=result.process_min,
            maximum=result.process_max,
        ),
        rotational_speed=MetricSummary(
            average=result.speed_avg,
            minimum=result.speed_min,
            maximum=result.speed_max,
        ),
        torque=MetricSummary(
            average=result.torque_avg,
            minimum=result.torque_min,
            maximum=result.torque_max,
        ),
        tool_wear=MetricSummary(
            average=result.wear_avg,
            minimum=result.wear_min,
            maximum=result.wear_max,
        ),
    )