
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from agenttest.testing.assertions import (
    Assertion,
    EqualsAssertion,
)


class TestCase(BaseModel):
    """Represents a single test case for an AI agent."""

    __test__ = False

    model_config = ConfigDict(arbitrary_types_allowed=True)

    name: str
    input: str
    expected_output: Any = None
    assertions: list[Assertion] = Field(default_factory=list)
    description: str | None = None

    def get_assertions(self) -> list[Assertion]:
        """Return configured assertions or a default equality assertion."""

        if self.assertions:
            return self.assertions

        return [EqualsAssertion(expected=self.expected_output)]
