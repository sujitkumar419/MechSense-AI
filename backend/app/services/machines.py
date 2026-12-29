from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.machine import Machine
from app.schemas.machine import MachineCreate, MachineUpdate


def create_machine(db: Session, machine_data: MachineCreate) -> Machine:
    machine = Machine(**machine_data.model_dump())
    db.add(machine)
    db.commit()
    db.refresh(machine)
    return machine


def get_machine(db: Session, machine_id: int) -> Machine | None:
    return db.get(Machine, machine_id)


def get_machines(db: Session, skip: int = 0, limit: int = 100) -> list[Machine]:
    statement = select(Machine).offset(skip).limit(limit)
    return list(db.scalars(statement).all())


def update_machine(
    db: Session,
    machine: Machine,
    machine_data: MachineUpdate,
) -> Machine:
    update_data = machine_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if value is None:
            raise ValueError(f"{field} cannot be null.")
        setattr(machine, field, value)

    if not update_data:
        raise ValueError("At least one field must be provided.")

    db.commit()
    db.refresh(machine)
    return machine


def delete_machine(db: Session, machine: Machine) -> None:
    db.delete(machine)
    db.commit()