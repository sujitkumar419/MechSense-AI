from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MetricSummary(BaseModel):
    average: float | None
    minimum: float | None
    maximum: float | None


class MachineMetricsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    machine_id: int
    reading_count: int
    period_start: datetime | None
    period_end: datetime | None

    air_temperature: MetricSummary
    process_temperature: MetricSummary
    rotational_speed: MetricSummary
    torque: MetricSummary
    tool_wear: MetricSummary