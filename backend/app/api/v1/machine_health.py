from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.machine_health import MachineHealthResponse
from app.services.machine_health import get_machine_health

router = APIRouter(prefix="/machines", tags=["Machine Health"])


@router.get("/{machine_id}/health", response_model=MachineHealthResponse)
def read_machine_health(
    machine_id: int,
    db: Session = Depends(get_db),
):
    result = get_machine_health(db, machine_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Machine not found.",
        )

    return result