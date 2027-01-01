from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


WorkflowType = Literal["machine_health_review"]
WorkflowStatus = Literal["pending", "running", "completed", "failed"]
ApprovalStatus = Literal["pending", "approved", "rejected"]


class AgentWorkflowCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    machine_id: int = Field(gt=0)
    workflow_type: WorkflowType = "machine_health_review"


class AgentWorkflowApproval(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["approved", "rejected"]
    note: str | None = Field(default=None, max_length=2000)


class AgentWorkflowResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    machine_id: int | None
    workflow_type: str
    status: str
    input_data: dict
    result: dict | None
    error_message: str | None
    approval_status: str
    approval_note: str | None
    reviewed_at: datetime | None
    created_at: datetime
    completed_at: datetime | None
