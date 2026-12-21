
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
    def failure_rate(self) -> float:
        executed = self.total - self.skipped

        if executed == 0:
            return 0.0

        return (self.failed / executed) * 100


    @property
    def skipped_results(self) -> list[TestResult]:
        return [result for result in self.results if result.skipped]


    @property
    def failed_results(self) -> list[TestResult]:
        return [
            result
            for result in self.results
            if not result.passed and not result.skipped
        ]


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

        case_names_set = set(case_names)

        for case in cases:
            for dependency in case.depends_on:
                if dependency not in case_names_set:
                    raise ValueError(
                        f"Test case '{case.name}' depends on "
                        f"unknown test case '{dependency}'."
                    )

                if dependency == case.name:
                    raise ValueError(
                        f"Test case '{case.name}' cannot depend on itself."
                    )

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

        # Validate dependency graph, including circular dependencies.
        self._get_ordered_cases(self.cases)

    def _get_ordered_cases(
        self,
        cases: list[TestCase],
    ) -> list[TestCase]:
        """Return test cases in dependency order using topological sorting."""

        case_by_name = {case.name: case for case in cases}

        original_order = {
            case.name: index
            for index, case in enumerate(cases)
        }

        # Number of dependencies each test case has.
        indegree = {
            case.name: 0
            for case in cases
        }

        # Maps each dependency to the cases that depend on it.
        dependents: dict[str, list[str]] = {
            case.name: []
            for case in cases
        }

        for case in cases:
            for dependency in case.depends_on:
                if dependency not in case_by_name:
                    raise ValueError(
                        f"Test case '{case.name}' depends on "
                        f"'{dependency}', which is not included "
                        "in the cases being executed."
                    )

                indegree[case.name] += 1
                dependents[dependency].append(case.name)

        # Start with cases that have no dependencies.
        ready = [
            case.name
            for case in cases
            if indegree[case.name] == 0
        ]

        ordered_cases = []

        while ready:
            current_name = ready.pop(0)
            ordered_cases.append(case_by_name[current_name])

            for dependent in dependents[current_name]:
                indegree[dependent] -= 1

                if indegree[dependent] == 0:
                    ready.append(dependent)

            # Preserve original order when multiple cases are ready.
            ready.sort(key=original_order.get)

        # If some cases remain, a circular dependency exists.
        if len(ordered_cases) != len(cases):
            raise ValueError(
                "Circular dependency detected between test cases."
            )

        return ordered_cases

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

    def _create_hook_failure_result(
        self,
        test_case: TestCase,
        stage: str,
        error: Exception,
    ) -> TestResult:
        """Create a failed result when a test hook fails."""

        return TestResult(
            test_name=test_case.name,
            actual_output=None,
            expected_output=test_case.expected_output,
            passed=False,
            assertion_results=[],
            execution_error=(
                f"{stage} failed: {type(error).__name__}: {error}"
            ),
            trace_id=None,
        )

    def _append_teardown_error(
        self,
        result: TestResult,
        error: Exception,
    ) -> None:
        """Mark a test as failed if its teardown hook fails."""

        teardown_error = (
            f"Teardown failed: {type(error).__name__}: {error}"
        )

        result.passed = False

        if result.execution_error:
            result.execution_error += f"; {teardown_error}"
        else:
            result.execution_error = teardown_error

    def _run_test_case_sync(
        self,
        test_case: TestCase,
    ) -> TestResult:
        """Execute one test case with synchronous hooks."""

        # Resolve fixtures before executing hooks.
        # Missing fixtures should raise ValueError.
        resolved_case = self._resolve_test_case(test_case)

        result = None
        stage = "Setup"

        try:
            if test_case.setup is not None:
                self._run_sync_hook(test_case.setup, "test setup")

            stage = "Execution"

            result = self.runner.run(
                self.agent,
                resolved_case,
            )

        except Exception as error:
            result = self._create_hook_failure_result(
                test_case,
                stage,
                error,
            )

        finally:
            if test_case.teardown is not None:
                try:
                    self._run_sync_hook(
                        test_case.teardown,
                        "test teardown",
                    )
                except Exception as error:
                    if result is None:
                        result = self._create_hook_failure_result(
                            test_case,
                            "Execution",
                            error,
                        )
                    else:
                        self._append_teardown_error(result, error)

        return result

    async def _run_test_case_async(
        self,
        test_case: TestCase,
    ) -> TestResult:
        """Execute one test case with synchronous or asynchronous hooks."""

        # Resolve fixtures before executing hooks.
        # Missing fixtures should raise ValueError.
        resolved_case = self._resolve_test_case(test_case)

        result = None
        stage = "Setup"

        try:
            if test_case.setup is not None:
                setup_result = test_case.setup()

                if inspect.isawaitable(setup_result):
                    await setup_result

            stage = "Execution"

            result = await self.runner.run_async(
                self.agent,
                resolved_case,
            )

        except Exception as error:
            result = self._create_hook_failure_result(
                test_case,
                stage,
                error,
            )

        finally:
            if test_case.teardown is not None:
                try:
                    teardown_result = test_case.teardown()

                    if inspect.isawaitable(teardown_result):
                        await teardown_result

                except Exception as error:
                    if result is None:
                        result = self._create_hook_failure_result(
                            test_case,
                            "Execution",
                            error,
                        )
                    else:
                        self._append_teardown_error(result, error)

        return result

    def _create_skipped_result(
    self,
    test_case: TestCase,
    failed_dependencies: list[str],
) -> TestResult:
        """Create a skipped result when a dependency has failed."""

        dependencies = ", ".join(failed_dependencies)

        return TestResult(
            test_name=test_case.name,
            actual_output=None,
            expected_output=test_case.expected_output,
            passed=False,
            assertion_results=[],
            execution_error=(
                f"Skipped because dependency test(s) failed or were skipped: "
                f"{dependencies}"
            ),
            trace_id=None,
            skipped=True,
        )
    def run(
    self,
    tags: list[str] | None = None,
) -> SuiteResult:
        """Execute selected test cases synchronously."""

        selected_cases = self._get_filtered_cases(tags)
        ordered_cases = self._get_ordered_cases(selected_cases)

        results: list[TestResult] = []
        results_by_name: dict[str, TestResult] = {}

        try:
            if self.setup is not None:
                self._run_sync_hook(self.setup, "setup")

            for test_case in ordered_cases:
                # Check whether any dependency failed or was skipped.
                failed_dependencies = [
                    dependency
                    for dependency in test_case.depends_on
                    if (
                        dependency not in results_by_name
                        or not results_by_name[dependency].passed
                        or results_by_name[dependency].skipped
                    )
                ]

                if failed_dependencies:
                    result = self._create_skipped_result(
                        test_case,
                        failed_dependencies,
                    )
                else:
                    result = self._run_test_case_sync(test_case)

                results.append(result)
                results_by_name[test_case.name] = result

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
        ordered_cases = self._get_ordered_cases(selected_cases)

        results: list[TestResult] = []
        results_by_name: dict[str, TestResult] = {}

        try:
            if self.setup is not None:
                setup_result = self.setup()

                if inspect.isawaitable(setup_result):
                    await setup_result

            for test_case in ordered_cases:
                # Check whether any dependency failed or was skipped.
                failed_dependencies = [
                    dependency
                    for dependency in test_case.depends_on
                    if (
                        dependency not in results_by_name
                        or not results_by_name[dependency].passed
                        or results_by_name[dependency].skipped
                    )
                ]

                if failed_dependencies:
                    result = self._create_skipped_result(
                        test_case,
                        failed_dependencies,
                    )
                else:
                    result = await self._run_test_case_async(test_case)

                results.append(result)
                results_by_name[test_case.name] = result

        finally:
            if self.teardown is not None:
                teardown_result = self.teardown()

                if inspect.isawaitable(teardown_result):
                    await teardown_result

        return SuiteResult(
            suite_name=self.name,
            results=results,
        )