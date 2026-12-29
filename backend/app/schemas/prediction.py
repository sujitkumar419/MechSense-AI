from pydantic import BaseModel, ConfigDict, Field


class FailurePredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    Type: str = Field(min_length=1, max_length=10)
    Air_temperature: float = Field(alias="Air temperature [K]", allow_inf_nan=False)
    Process_temperature: float = Field(alias="Process temperature [K]", allow_inf_nan=False)
    Rotational_speed: float = Field(alias="Rotational speed [rpm]", allow_inf_nan=False)
    Torque: float = Field(alias="Torque [Nm]", allow_inf_nan=False)
    Tool_wear: float = Field(alias="Tool wear [min]", allow_inf_nan=False)


class FailurePredictionResponse(BaseModel):
    failure_probability: float
    prediction: int
    threshold: float
    status: str