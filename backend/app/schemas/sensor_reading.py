from datetime import datetime
from typing import Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class SensorReadingCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    machine_id: int = Field(gt=0)
    product_type: Literal["L", "M", "H"]

    air_temperature: float = Field(gt=0, allow_inf_nan=False)
    process_temperature: float = Field(gt=0, allow_inf_nan=False)
    rotational_speed: float = Field(gt=0, allow_inf_nan=False)
    torque: float = Field(gt=0, allow_inf_nan=False)
    tool_wear: float = Field(ge=0, allow_inf_nan=False)


class SensorReadingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    machine_id: int
    product_type: Literal["L", "M", "H"] = Field(
        validation_alias=AliasChoices("machine_type", "product_type"),
        serialization_alias="product_type",
    )
    air_temperature: float
    process_temperature: float
    rotational_speed: float
    torque: float
    tool_wear: float
    recorded_at: datetime