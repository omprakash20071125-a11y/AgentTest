from typing import Any

from pydantic import BaseModel, ConfigDict


class TestCase(BaseModel):
    """Represents a single test case for an AI agent."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    name: str
    input: str
    expected_output: Any = None
    description: str | None = None
