from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agent_workflow import AgentWorkflow
from app.services.machine_health import get_machine_health


def create_workflow(
    db: Session,
    machine_id: int,
    workflow_type: str,
) -> AgentWorkflow | None:
    health = get_machine_health(db, machine_id)

    if health is None:
        return None

    workflow = AgentWorkflow(
        machine_id=machine_id,
        workflow_type=workflow_type,
        status="running",
        input_data={"machine_id": machine_id},
        approval_status="pending",
    )

    db.add(workflow)

    try:
        sensor = health.latest_sensor_reading
        prediction = health.latest_prediction

        sensor_data = (
            sensor.model_dump(mode="json")
            if sensor is not None
            else None
        )
        prediction_data = (
            prediction.model_dump(mode="json")
            if prediction is not None
            else None
        )

        if prediction is None:
            risk_assessment = "unavailable"
        elif prediction.predicted_failure:
            risk_assessment = "model_threshold_exceeded"
        else:
            risk_assessment = "below_model_threshold"

        workflow.result = {
            "machine": health.machine.model_dump(mode="json"),
            "latest_sensor_reading": sensor_data,
            "latest_prediction": prediction_data,
            "risk_assessment": risk_assessment,
            "limitations": [
                "This report is decision support, not an engineering diagnosis.",
                "Failure probability is a model estimate, not confirmed failure.",
                "Qualified engineer review is required before consequential action.",
                "This workflow does not control or shut down equipment.",
            ],
        }
        workflow.status = "completed"
        workflow.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(workflow)
        return workflow

    except Exception:
        db.rollback()
        raise


def get_workflow(db: Session, workflow_id: int) -> AgentWorkflow | None:
    return db.get(AgentWorkflow, workflow_id)


def list_workflows(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[AgentWorkflow]:
    statement = (
        select(AgentWorkflow)
        .order_by(AgentWorkflow.created_at.desc(), AgentWorkflow.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


def review_workflow(
    db: Session,
    workflow_id: int,
    decision: str,
    note: str | None = None,
) -> AgentWorkflow | None:
    workflow = db.get(AgentWorkflow, workflow_id)

    if workflow is None:
        return None

    if workflow.status != "completed":
        raise ValueError("Only completed workflows can be reviewed.")

    if workflow.approval_status != "pending":
        raise ValueError("This workflow has already been reviewed.")

    workflow.approval_status = decision
    workflow.approval_note = note
    workflow.reviewed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(workflow)
    return workflow
