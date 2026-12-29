from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.machine import MachineCreate, MachineResponse, MachineUpdate
from app.services.machines import (
    create_machine,
    delete_machine,
    get_machine,
    get_machines,
    update_machine,
)

router = APIRouter(prefix="/machines", tags=["Machines"])


@router.post(
    "",
    response_model=MachineResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_machine(
    machine_data: MachineCreate,
    db: Session = Depends(get_db),
):
    try:
        return create_machine(db, machine_data)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Machine code already exists.",
        ) from exc


@router.get("", response_model=list[MachineResponse])
def list_machines(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return get_machines(db, skip=skip, limit=limit)


@router.get("/{machine_id}", response_model=MachineResponse)
def retrieve_machine(
    machine_id: int,
    db: Session = Depends(get_db),
):
    machine = get_machine(db, machine_id)
    if machine is None:
        raise HTTPException(status_code=404, detail="Machine not found.")
    return machine


@router.patch("/{machine_id}", response_model=MachineResponse)
def modify_machine(
    machine_id: int,
    machine_data: MachineUpdate,
    db: Session = Depends(get_db),
):
    machine = get_machine(db, machine_id)
    if machine is None:
        raise HTTPException(status_code=404, detail="Machine not found.")

    try:
        return update_machine(db, machine, machine_data)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Machine update conflicts with existing data.",
        ) from exc


@router.delete("/{machine_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_machine(
    machine_id: int,
    db: Session = Depends(get_db),
):
    machine = get_machine(db, machine_id)
    if machine is None:
        raise HTTPException(status_code=404, detail="Machine not found.")

    delete_machine(db, machine)