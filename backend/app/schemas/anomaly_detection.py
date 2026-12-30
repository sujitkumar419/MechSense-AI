from pydantic import BaseModel


class AnomalyDetectionResponse(BaseModel):
    anomaly_score: float
    is_anomaly: bool
    status: str