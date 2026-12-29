from fastapi import APIRouter, HTTPException

from app.schemas.prediction import (
    FailurePredictionRequest,
    FailurePredictionResponse,
)
from app.services.failure_prediction import predict_failure

router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.post("/failure", response_model=FailurePredictionResponse)
def predict_machine_failure(request: FailurePredictionRequest):
    try:
        sensor_readings = request.model_dump(by_alias=True)
        result = predict_failure(sensor_readings)
        return result
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Failure prediction could not be completed.",
        ) from exc