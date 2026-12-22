
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from agenttest.core.agent import Agent
from agenttest.core.executor import Executor
from agenttest.testing.assertions import (
    Assertion,
    AssertionResult,
    EqualsAssertion,
)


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

    def get_assertions(self) -> list[Assertion]:
        if self.assertions:
            return self.assertions

        if "expected_output" in self.model_fields_set:
            return [EqualsAssertion(expected=self.expected_output)]

        return []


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


@dataclass
class ScenarioStepResult:
    """Stores the result of executing one scenario step."""

    step_name: str
    actual_output: Any = None
    expected_output: Any = None
    passed: bool = False
    assertion_results: list[AssertionResult] = field(default_factory=list)
    execution_error: str | None = None
    trace_id: str | None = None
    skipped: bool = False


@dataclass
class ScenarioResult:
    """Stores the complete result of a scenario execution."""

    scenario_name: str
    results: list[ScenarioStepResult] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def passed(self) -> int:
        return sum(result.passed for result in self.results)

    @property
    def skipped(self) -> int:
        return sum(result.skipped for result in self.results)

    @property
    def failed(self) -> int:
        return sum(
            not result.passed and not result.skipped
            for result in self.results
        )

    @property
    def pass_rate(self) -> float:
        executed = self.total - self.skipped
        if executed == 0:
            return 0.0
        return (self.passed / executed) * 100

    @property
    def success(self) -> bool:
        return self.total > 0 and self.failed == 0 and self.skipped == 0

    @property
    def failed_steps(self) -> list[ScenarioStepResult]:
        return [
            result
            for result in self.results
            if not result.passed and not result.skipped
        ]

    @property
    def skipped_steps(self) -> list[ScenarioStepResult]:
        return [result for result in self.results if result.skipped]

    def get_step_result(self, step_name: str) -> ScenarioStepResult | None:
        for result in self.results:
            if result.step_name == step_name:
                return result
        return None


class ScenarioRunner:
    """Executes multi-step scenarios against an agent."""

    def __init__(self, executor: Executor | None = None):
        self.executor = executor or Executor()

    @staticmethod
    def _evaluate_step(
        step: ScenarioStep,
        execution: Any,
    ) -> ScenarioStepResult:
        assertion_results = []

        if execution.success:
            for assertion in step.get_assertions():
                assertion_results.append(
                    assertion.evaluate(execution.output)
                )

        passed = (
            execution.success
            and all(result.passed for result in assertion_results)
        )

        return ScenarioStepResult(
            step_name=step.name,
            actual_output=execution.output,
            expected_output=step.expected_output,
            passed=passed,
            assertion_results=assertion_results,
            execution_error=execution.error,
            trace_id=execution.trace_id,
        )

    @staticmethod
    def _create_skipped_result(
        step: ScenarioStep,
    ) -> ScenarioStepResult:
        return ScenarioStepResult(
            step_name=step.name,
            expected_output=step.expected_output,
            passed=False,
            execution_error="Skipped because a previous scenario step failed.",
            skipped=True,
        )

    def run(
        self,
        agent: Agent,
        scenario: ScenarioTestCase,
    ) -> ScenarioResult:
        """Execute a scenario synchronously."""

        results = []
        history = []
        should_skip = False

        for step in scenario.steps:
            if should_skip:
                results.append(self._create_skipped_result(step))
                continue

            execution = self.executor.execute_with_history(
                agent,
                step.input,
                history,
            )

            result = self._evaluate_step(step, execution)
            results.append(result)

            if execution.success:
                history.extend([
                    {"role": "user", "content": step.input},
                    {"role": "assistant", "content": execution.output},
                ])

            if not result.passed and scenario.stop_on_failure:
                should_skip = True

        return ScenarioResult(
            scenario_name=scenario.name,
            results=results,
        )

    async def run_async(
        self,
        agent: Agent,
        scenario: ScenarioTestCase,
    ) -> ScenarioResult:
        """Execute a scenario asynchronously."""

        results = []
        history = []
        should_skip = False

        for step in scenario.steps:
            if should_skip:
                results.append(self._create_skipped_result(step))
                continue

            execution = await self.executor.execute_with_history_async(
                agent,
                step.input,
                history,
            )

            result = self._evaluate_step(step, execution)
            results.append(result)

            if execution.success:
                history.extend([
                    {"role": "user", "content": step.input},
                    {"role": "assistant", "content": execution.output},
                ])

            if not result.passed and scenario.stop_on_failure:
                should_skip = True

        return ScenarioResult(
            scenario_name=scenario.name,
            results=results,
        )
