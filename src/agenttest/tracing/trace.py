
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
