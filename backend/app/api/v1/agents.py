from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.agent_workflow import (
    AgentWorkflowApproval,
    AgentWorkflowCreate,
    AgentWorkflowResponse,
)
from app.services.agent_workflow import (
    create_workflow,
    get_workflow,
    list_workflows,
    review_workflow,
)

router = APIRouter(prefix="/agents/workflows", tags=["Agent Workflows"])


@router.post(
    "",
    response_model=AgentWorkflowResponse,
    status_code=status.HTTP_201_CREATED,
)
def run_workflow(
    payload: AgentWorkflowCreate,
    db: Session = Depends(get_db),
):
    workflow = create_workflow(
        db=db,
        machine_id=payload.machine_id,
        workflow_type=payload.workflow_type,
    )

    if workflow is None:
        raise HTTPException(status_code=404, detail="Machine not found.")

    return workflow


@router.get("", response_model=list[AgentWorkflowResponse])
def read_workflows(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return list_workflows(db, skip=skip, limit=limit)


@router.get("/{workflow_id}", response_model=AgentWorkflowResponse)
def read_workflow(
    workflow_id: int,
    db: Session = Depends(get_db),
):
    workflow = get_workflow(db, workflow_id)

    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found.")

    return workflow


@router.post(
    "/{workflow_id}/approval",
    response_model=AgentWorkflowResponse,
)
def approve_workflow(
    workflow_id: int,
    payload: AgentWorkflowApproval,
    db: Session = Depends(get_db),
):
    try:
        workflow = review_workflow(
            db=db,
            workflow_id=workflow_id,
            decision=payload.decision,
            note=payload.note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found.")

    return workflow
