
import inspect
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from agenttest.core.agent import Agent
from agenttest.testing.case import TestCase
from agenttest.testing.runner import TestResult, TestRunner


@dataclass
class SuiteResult:
    """Stores the results of an entire test suite."""

    suite_name: str
    results: list[TestResult] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def passed(self) -> int:
        return sum(result.passed for result in self.results)

    @property
    def failed(self) -> int:
        return self.total - self.passed

    @property
    def pass_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return (self.passed / self.total) * 100

    @property
    def successful_results(self) -> list[TestResult]:
        return [result for result in self.results if result.passed]

    @property
    def failed_results(self) -> list[TestResult]:
        return [result for result in self.results if not result.passed]

    @property
    def failure_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return (self.failed / self.total) * 100

    def get_result(self, test_name: str) -> TestResult | None:
        for result in self.results:
            if result.test_name == test_name:
                return result
        return None


class TestSuite:
    """Groups and executes multiple test cases against an agent."""

    __test__ = False

    def __init__(
        self,
        name: str,
        agent: Agent,
        cases: list[TestCase],
        runner: TestRunner | None = None,
        setup: Callable[[], Any] | None = None,
        teardown: Callable[[], Any] | None = None,
        fixtures: dict[str, Any] | None = None,
    ):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Test suite name cannot be empty.")

        if not isinstance(agent, Agent):
            raise TypeError("agent must be an Agent instance.")

        if not isinstance(cases, list):
            raise TypeError("cases must be a list of TestCase instances.")

        if not all(isinstance(case, TestCase) for case in cases):
            raise TypeError("Every item in cases must be a TestCase instance.")

        case_names = [case.name for case in cases]

        if len(case_names) != len(set(case_names)):
            raise ValueError("Test case names must be unique within a suite.")

        if runner is not None and not isinstance(runner, TestRunner):
            raise TypeError("runner must be a TestRunner instance.")

        if setup is not None and not callable(setup):
            raise TypeError("setup must be callable.")

        if teardown is not None and not callable(teardown):
            raise TypeError("teardown must be callable.")

        if fixtures is not None and not isinstance(fixtures, dict):
            raise TypeError("fixtures must be a dictionary.")

        self.name = name
        self.agent = agent
        self.cases = list(cases)
        self.runner = runner or TestRunner()
        self.setup = setup
        self.teardown = teardown
        self.fixtures = dict(fixtures or {})

    def _resolve_test_case(self, test_case: TestCase) -> TestCase:
        """Resolve fixture placeholders in a test case's input."""

        try:
            resolved_input = test_case.input.format_map(self.fixtures)

        except KeyError as error:
            raise ValueError(
                f"Missing fixture: {error.args[0]}"
            ) from error

        return test_case.model_copy(
            update={"input": resolved_input}
        )

    def _run_sync_hook(self, hook: Callable, hook_name: str) -> None:
        """Execute a synchronous hook and reject awaitable results."""

        result = hook()

        if inspect.isawaitable(result):
            if inspect.iscoroutine(result):
                result.close()

            raise TypeError(
                f"{hook_name} must be synchronous when using run(). "
                "Use run_async() for asynchronous hooks."
            )

    def _get_filtered_cases(
        self,
        tags: list[str] | None = None,
    ) -> list[TestCase]:
        """Return test cases matching at least one requested tag."""

        if tags is None:
            return self.cases

        if not isinstance(tags, list):
            raise TypeError("tags must be a list of strings.")

        if not tags:
            raise ValueError("At least one tag must be provided.")

        if not all(isinstance(tag, str) and tag.strip() for tag in tags):
            raise ValueError("Every tag must be a non-empty string.")

        if len(tags) != len(set(tags)):
            raise ValueError("Tags must be unique.")

        requested_tags = set(tags)

        return [
            case
            for case in self.cases
            if requested_tags.intersection(case.tags)
        ]

    def run(self, tags: list[str] | None = None) -> SuiteResult:
        """Execute selected test cases synchronously."""

        selected_cases = self._get_filtered_cases(tags)
        results = []

        try:
            if self.setup is not None:
                self._run_sync_hook(self.setup, "setup")

            for test_case in selected_cases:
                resolved_case = self._resolve_test_case(test_case)

                result = self.runner.run(
                    self.agent,
                    resolved_case,
                )
                results.append(result)

        finally:
            if self.teardown is not None:
                self._run_sync_hook(self.teardown, "teardown")

        return SuiteResult(
            suite_name=self.name,
            results=results,
        )

    async def run_async(
        self,
        tags: list[str] | None = None,
    ) -> SuiteResult:
        """Execute selected test cases asynchronously."""

        selected_cases = self._get_filtered_cases(tags)
        results = []

        try:
            if self.setup is not None:
                setup_result = self.setup()

                if inspect.isawaitable(setup_result):
                    await setup_result

            for test_case in selected_cases:
                resolved_case = self._resolve_test_case(test_case)

                result = await self.runner.run_async(
                    self.agent,
                    resolved_case,
                )
                results.append(result)

        finally:
            if self.teardown is not None:
                teardown_result = self.teardown()

                if inspect.isawaitable(teardown_result):
                    await teardown_result

        return SuiteResult(
            suite_name=self.name,
            results=results,
        )
