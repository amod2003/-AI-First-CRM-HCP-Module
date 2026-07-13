import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ChatRequest(BaseModel):
    session_id: uuid.UUID
    rep_id: uuid.UUID
    message: str


class ToolCallResult(BaseModel):
    tool_name: str
    input: dict[str, Any]
    output: dict[str, Any]


class ChatResponse(BaseModel):
    reply: str
    tool_calls: list[ToolCallResult] = []
    interaction: dict[str, Any] | None = None


class ChatMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    role: str
    content: str
    tool_name: str | None = None
    tool_output: dict[str, Any] | None = None
    created_at: datetime
