from fastapi import APIRouter, HTTPException

from app.schemas.prediction import FailurePredictionRequest
from app.schemas.anomaly_detection import AnomalyDetectionResponse
from app.services.anomaly_detection import detect_anomaly

router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.post("/anomaly", response_model=AnomalyDetectionResponse)
def detect_machine_anomaly(request: FailurePredictionRequest):
    try:
        sensor_readings = request.model_dump(by_alias=True)
        return detect_anomaly(sensor_readings)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Anomaly detection could not be completed.",
        ) from exc