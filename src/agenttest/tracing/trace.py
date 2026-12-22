
from datetime import datetime, timezone
from uuid import uuid4

from pydantic import BaseModel, Field

from agenttest.tracing.events import TraceEvent


class Trace(BaseModel):
    """Stores the complete event history of an agent execution."""

    trace_id: str = Field(default_factory=lambda: str(uuid4()))

    agent_name: str
    
    started_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    events: list[TraceEvent] = Field(default_factory=list)

    def add_event(self, event: TraceEvent) -> None:
        self.events.append(event)

    def get_events(
        self,
        event_type: str | None = None,
    ) -> list[TraceEvent]:
        """Return all events, optionally filtered by event type."""
        if event_type is None:
            return list(self.events)

        return [
            event
            for event in self.events
            if event.event_type == event_type
        ]


    def get_call_events(self, call_id: str) -> list[TraceEvent]:
        """Return all events associated with a particular call."""
        return [
            event
            for event in self.events
            if event.data.get("call_id") == call_id
        ]


    @property
    def tool_events(self) -> list[TraceEvent]:
        """Return all tool-related events."""
        return [
            event
            for event in self.events
            if event.event_type.startswith("tool.")
        ]


    @property
    def llm_events(self) -> list[TraceEvent]:
        """Return all LLM-related events."""
        return [
            event
            for event in self.events
            if event.event_type.startswith("llm.")
        ]


    @property
    def tool_call_count(self) -> int:
        """Return the number of tool calls started."""
        return len(self.get_events("tool.started"))


    @property
    def llm_call_count(self) -> int:
        """Return the number of LLM calls started."""
        return len(self.get_events("llm.started"))

    @property
    def event_count(self) -> int:
        return len(self.events)

    @property
    def status(self) -> str:
        for event in reversed(self.events):
            if event.event_type == "agent.completed":
                return "completed"

            if event.event_type == "agent.failed":
                return "failed"

        return "running"

    @property
    def duration(self) -> float | None:
        for event in reversed(self.events):
            if event.event_type in {
                "agent.completed",
                "agent.failed"
            }:
                return event.data.get("duration")

        return None
    @property
    def error_type(self) -> str | None:
        """Return the exception type if the execution failed."""

        for event in reversed(self.events):
            if event.event_type == "agent.failed":
                return event.data.get("error_type")

        return None
    
    @property
    def error(self) -> str | None:
        """Return the error message if the execution failed."""

        for event in reversed(self.events):
            if event.event_type == "agent.failed":
                return event.data.get("error")

        return None


    def to_dict(self) -> dict:
        """Export the trace as a JSON-compatible dictionary."""
        return self.model_dump(mode="json")


    def to_json(self, indent: int = 2) -> str:
        """Export the trace as a JSON string."""
        return self.model_dump_json(indent=indent)
