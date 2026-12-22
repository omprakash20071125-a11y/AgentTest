from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator


class TraceEvent(BaseModel):
    """Represents an observable event during agent execution."""

    event_type: str
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    data: dict[str, Any] = Field(default_factory=dict)


class ToolCallStartedEvent(TraceEvent):
    """Records the beginning of a tool invocation."""

    event_type: Literal["tool.started"] = "tool.started"
    call_id: str = Field(default_factory=lambda: str(uuid4()))
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def populate_data(self):
        self.data.update({
            "call_id": self.call_id,
            "tool_name": self.tool_name,
            "arguments": self.arguments,
        })
        return self


class ToolCallCompletedEvent(TraceEvent):
    """Records a successfully completed tool invocation."""

    event_type: Literal["tool.completed"] = "tool.completed"
    call_id: str
    tool_name: str
    result: Any = None
    duration: float

    @model_validator(mode="after")
    def populate_data(self):
        self.data.update({
            "call_id": self.call_id,
            "tool_name": self.tool_name,
            "result": self.result,
            "duration": self.duration,
        })
        return self


class ToolCallFailedEvent(TraceEvent):
    """Records a failed tool invocation."""

    event_type: Literal["tool.failed"] = "tool.failed"
    call_id: str
    tool_name: str
    error: str
    error_type: str
    duration: float

    @model_validator(mode="after")
    def populate_data(self):
        self.data.update({
            "call_id": self.call_id,
            "tool_name": self.tool_name,
            "error": self.error,
            "error_type": self.error_type,
            "duration": self.duration,
        })
        return self


class LLMCallStartedEvent(TraceEvent):
    """Records the beginning of an LLM invocation."""

    event_type: Literal["llm.started"] = "llm.started"
    call_id: str = Field(default_factory=lambda: str(uuid4()))
    provider: str | None = None
    model: str
    prompt: str | None = None

    @model_validator(mode="after")
    def populate_data(self):
        self.data.update({
            "call_id": self.call_id,
            "provider": self.provider,
            "model": self.model,
            "prompt": self.prompt,
        })
        return self


class LLMCallCompletedEvent(TraceEvent):
    """Records a successfully completed LLM invocation."""

    event_type: Literal["llm.completed"] = "llm.completed"
    call_id: str
    provider: str | None = None
    model: str
    response: Any = None
    duration: float
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None

    @model_validator(mode="after")
    def populate_data(self):
        self.data.update({
            "call_id": self.call_id,
            "provider": self.provider,
            "model": self.model,
            "response": self.response,
            "duration": self.duration,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
        })
        return self


class LLMCallFailedEvent(TraceEvent):
    """Records a failed LLM invocation."""

    event_type: Literal["llm.failed"] = "llm.failed"
    call_id: str
    provider: str | None = None
    model: str
    error: str
    error_type: str
    duration: float

    @model_validator(mode="after")
    def populate_data(self):
        self.data.update({
            "call_id": self.call_id,
            "provider": self.provider,
            "model": self.model,
            "error": self.error,
            "error_type": self.error_type,
            "duration": self.duration,
        })
        return self