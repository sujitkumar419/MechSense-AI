from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


MachineStatus = Literal[
    "healthy",
    "warning",
    "critical",
    "learning",
    "unknown",
]


class MachineCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    machine_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    machine_type: str = Field(min_length=1, max_length=100)
    status: MachineStatus = "unknown"


class MachineUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=100)
    machine_type: str | None = Field(default=None, min_length=1, max_length=100)
    status: MachineStatus | None = None


class MachineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    machine_code: str
    name: str
    machine_type: str
    status: MachineStatus