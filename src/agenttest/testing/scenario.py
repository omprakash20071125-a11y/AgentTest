
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from agenttest.testing.assertions import Assertion


class ScenarioStep(BaseModel):
    """Represents one step in an agent workflow."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    name: str
    input: str
    expected_output: Any = None
    assertions: list[Assertion] = Field(default_factory=list)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Step name cannot be empty.")
        return value

    @field_validator("input")
    @classmethod
    def validate_input(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Step input cannot be empty.")
        return value


class ScenarioTestCase(BaseModel):
    """Represents a multi-step agent workflow."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    name: str
    steps: list[ScenarioStep]
    description: str | None = None
    stop_on_failure: bool = True

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Scenario name cannot be empty.")
        return value

    @field_validator("steps")
    @classmethod
    def validate_steps(
        cls,
        steps: list[ScenarioStep],
    ) -> list[ScenarioStep]:
        if not steps:
            raise ValueError("A scenario must contain at least one step.")

        names = [step.name for step in steps]

        if len(names) != len(set(names)):
            raise ValueError("Scenario step names must be unique.")

        return steps
