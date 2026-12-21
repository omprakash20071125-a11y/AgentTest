
from dataclasses import dataclass, field
from typing import Any

from agenttest.core.agent import Agent
from agenttest.core.executor import Executor
from agenttest.testing.assertions import AssertionResult
from agenttest.testing.case import TestCase


@dataclass
class TestResult:
    """Stores the result of a single agent test."""

    test_name: str
    actual_output: Any
    expected_output: Any
    passed: bool
    assertion_results: list[AssertionResult] = field(default_factory=list)
    execution_error: str | None = None
    trace_id: str | None = None
    skipped: bool = False


class TestRunner:
    """Executes test cases against registered agents."""

    __test__ = False

    def __init__(self, executor: Executor | None = None):
        self.executor = executor or Executor()

    def _evaluate(
        self,
        test_case: TestCase,
        actual_output: Any,
        execution_success: bool,
    ) -> list[AssertionResult]:

        if not execution_success:
            return []

        assertions = test_case.get_assertions()

        return [
            assertion.evaluate(actual_output)
            for assertion in assertions
        ]

    def run(self, agent: Agent, test_case: TestCase) -> TestResult:
        """Run a test case against a synchronous agent."""

        execution = self.executor.execute(agent, test_case.input)

        assertion_results = self._evaluate(
            test_case,
            execution.output,
            execution.success,
        )

        passed = (
            execution.success
            and all(result.passed for result in assertion_results)
        )

        return TestResult(
            test_name=test_case.name,
            actual_output=execution.output,
            expected_output=test_case.expected_output,
            passed=passed,
            assertion_results=assertion_results,
            execution_error=execution.error,
            trace_id=execution.trace_id,
        )

    async def run_async(
        self,
        agent: Agent,
        test_case: TestCase,
    ) -> TestResult:
        """Run a test case against an asynchronous agent."""

        execution = await self.executor.execute_async(
            agent,
            test_case.input,
        )

        assertion_results = self._evaluate(
            test_case,
            execution.output,
            execution.success,
        )

        passed = (
            execution.success
            and all(result.passed for result in assertion_results)
        )

        return TestResult(
            test_name=test_case.name,
            actual_output=execution.output,
            expected_output=test_case.expected_output,
            passed=passed,
            assertion_results=assertion_results,
            execution_error=execution.error,
            trace_id=execution.trace_id,
        )
