from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.sensor_reading import (
    SensorReadingCreate,
    SensorReadingResponse,
)
from app.services.machines import get_machine
from app.services.sensor_readings import (
    create_sensor_reading,
    get_machine_sensor_readings,
    get_sensor_reading,
)

router = APIRouter(tags=["Sensor Readings"])


@router.post(
    "/sensor-readings",
    response_model=SensorReadingResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_sensor_reading(
    reading_data: SensorReadingCreate,
    db: Session = Depends(get_db),
):
    try:
        return create_sensor_reading(db, reading_data)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/sensor-readings/{reading_id}",
    response_model=SensorReadingResponse,
)
def retrieve_sensor_reading(
    reading_id: int,
    db: Session = Depends(get_db),
):
    reading = get_sensor_reading(db, reading_id)

    if reading is None:
        raise HTTPException(status_code=404, detail="Sensor reading not found.")

    return reading


@router.get(
    "/machines/{machine_id}/sensor-readings",
    response_model=list[SensorReadingResponse],
)
def list_machine_sensor_readings(
    machine_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    machine = get_machine(db, machine_id)

    if machine is None:
        raise HTTPException(status_code=404, detail="Machine not found.")

    return get_machine_sensor_readings(
        db,
        machine_id=machine_id,
        skip=skip,
        limit=limit,
    )