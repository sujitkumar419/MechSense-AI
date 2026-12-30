from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.machine_metrics import MachineMetricsResponse
from app.services.machine_metrics import get_machine_metrics


router = APIRouter(prefix="/machines", tags=["Machine Metrics"])


@router.get("/{machine_id}/metrics", response_model=MachineMetricsResponse)
def read_machine_metrics(
    machine_id: int,
    start_time: datetime | None = Query(default=None),
    end_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    if start_time is not None and end_time is not None:
        start_aware = start_time.utcoffset() is not None
        end_aware = end_time.utcoffset() is not None

        if start_aware != end_aware:
            raise HTTPException(
                status_code=422,
                detail="start_time and end_time must use compatible timezone information.",
            )

        if start_time > end_time:
            raise HTTPException(
                status_code=422,
                detail="start_time must be earlier than or equal to end_time.",
            )

    result = get_machine_metrics(
        db=db,
        machine_id=machine_id,
        start_time=start_time,
        end_time=end_time,
    )

    if result is None:
        raise HTTPException(status_code=404, detail="Machine not found.")

    return result