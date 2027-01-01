from pydantic import BaseModel, ConfigDict, Field


class CopilotChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(min_length=3, max_length=200)
    top_k: int = Field(default=5, ge=1, le=10)


class CopilotSource(BaseModel):
    document_id: int
    title: str
    chunk_index: int


class CopilotChatResponse(BaseModel):
    query: str
    answer: str
    grounded: bool
    sources: list[CopilotSource]
