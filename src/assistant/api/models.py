"""Request / response contracts of the HTTP API."""
from typing import Literal
from pydantic import BaseModel, Field, field_validator

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str | None = Field(
        default=None, max_length=64, pattern=r"^[A-Za-z0-9_-]+$",
        description="Omit on the first message; reuse the returned id afterwards.",
    )

    @field_validator("message")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("message must not be blank")
        return v

class ToolCallInfo(BaseModel):
    name: str
    args: dict
    result: str
    status: Literal["success", "error"]

class ChatResponse(BaseModel):
    session_id: str
    reply: str
    tool_calls: list[ToolCallInfo]

class ToolDescription(BaseModel):
    name: str
    description: str

class HealthResponse(BaseModel):
    status: Literal["ok"]
    provider: str
    model: str
