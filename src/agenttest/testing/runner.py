from dataclasses import dataclass
from typing import Any

from agenttest.core.agent import Agent
from agenttest.core.executor import Executor
from agenttest.testing.case import TestCase


@dataclass
class TestResult:
    """Stores the result of a single agent test."""

    test_name: str
    actual_output: Any
    expected_output: Any
    passed: bool
    execution_error: str | None = None
    trace_id: str | None = None


class TestRunner:
    """Executes test cases against registered agents."""

    def __init__(self, executor: Executor | None = None):
        self.executor = executor or Executor()

    def run(self, agent: Agent, test_case: TestCase) -> TestResult:
        """Run a test case against a synchronous agent."""
        
        execution = self.executor.execute(agent, test_case.input)

        passed = (
            execution.success
            and execution.output == test_case.expected_output
        )

        return TestResult(
            test_name=test_case.name,
            actual_output=execution.output,
            expected_output=test_case.expected_output,
            passed=passed,
            execution_error=execution.error,
            trace_id=execution.trace_id,
        )

    async def run_async(self,agent: Agent,test_case: TestCase) -> TestResult:
        """Run a test case against an asynchronous agent."""

        execution = await self.executor.execute_async(
            agent,
            test_case.input
        )

        passed = (
            execution.success
            and execution.output == test_case.expected_output
        )

        return TestResult(
            test_name=test_case.name,
            actual_output=execution.output,
            expected_output=test_case.expected_output,
            passed=passed,
            execution_error=execution.error,
            trace_id=execution.trace_id,
        )
