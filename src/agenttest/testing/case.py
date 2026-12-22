
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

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
    tags: list[str] = Field(default_factory=list)
    setup: Callable[[], Any] | None = None
    teardown: Callable[[], Any] | None = None
    depends_on: list[str] = Field(default_factory=list)

    def get_assertions(self) -> list[Assertion]:
        if self.assertions:
            return self.assertions

        # Only apply default equality when expected_output was explicitly provided.
        if "expected_output" in self.model_fields_set:
            return [EqualsAssertion(expected=self.expected_output)]

        # No expected output means there is nothing to assert.
        return []

    @classmethod
    def parametrize(
        cls,
        name: str,
        cases: list[tuple[str, Any]],
        assertions: list[Assertion] | None = None,
    ) -> list["TestCase"]:
        """Generate multiple test cases from input and expected output pairs."""

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Parameterized test name cannot be empty.")

        if not isinstance(cases, list):
            raise TypeError("cases must be a list of input/output pairs.")

        if assertions is not None:
            if not isinstance(assertions, list):
                raise TypeError("assertions must be a list of Assertion instances.")

            if not all(isinstance(assertion, Assertion) for assertion in assertions):
                raise TypeError("Every item in assertions must be an Assertion instance.")

        for index, case in enumerate(cases):
            if not isinstance(case, tuple) or len(case) != 2:
                raise ValueError(
                    f"Case at index {index} must be a tuple containing input and expected output."
                )

            if not isinstance(case[0], str):
                raise TypeError(
                    f"Input at index {index} must be a string."
                )

        return [
            cls(
                name=f"{name}_{index + 1}",
                input=test_input,
                expected_output=expected_output,
                assertions=list(assertions) if assertions is not None else [],
            )
            for index, (test_input, expected_output) in enumerate(cases)
        ]
    
    @field_validator("tags")
    @classmethod
    def validate_tags(cls, tags: list[str]) -> list[str]:
            if not all(isinstance(tag, str) and tag.strip() for tag in tags):
                raise ValueError("Every tag must be a non-empty string.")

            if len(tags) != len(set(tags)):
                raise ValueError("Tags must be unique.")

            return tags

    @field_validator("depends_on")
    @classmethod
    def validate_dependencies(cls, dependencies: list[str]) -> list[str]:
        if not all(
            isinstance(dependency, str) and dependency.strip()
            for dependency in dependencies
        ):
            raise ValueError(
                "Every dependency must be a non-empty string."
            )

        if len(dependencies) != len(set(dependencies)):
            raise ValueError("Dependencies must be unique.")

        return dependencies