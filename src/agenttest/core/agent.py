
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Agent(BaseModel):
    """Represents an agent registered with AgentTest."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    name: str = "unnamed_agent"
    runner: Callable[..., Any] = Field(exclude=True)
    
    @classmethod
    def from_callable(
        cls,
        runner: Callable[..., Any],
        name: str | None = None
    ) -> "Agent":
        return cls(
            name=name or getattr(runner, "__name__", "unnamed_agent"),
            runner=runner
        )
