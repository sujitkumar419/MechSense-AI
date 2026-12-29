from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.machine import MachineResponse
from app.schemas.sensor_reading import SensorReadingResponse


class LatestPredictionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    failure_probability: float
    threshold: float
    predicted_failure: bool
    created_at: datetime


class MachineHealthResponse(BaseModel):
    machine: MachineResponse
    latest_sensor_reading: SensorReadingResponse | None
    latest_prediction: LatestPredictionResponse | None