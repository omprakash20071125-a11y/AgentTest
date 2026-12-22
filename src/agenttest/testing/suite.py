
import inspect
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from exceptiongroup import ExceptionGroup

from agenttest.core.agent import Agent
from agenttest.testing.case import TestCase
from agenttest.testing.fixtures import (
    Fixture,
    FixtureCache,
    FixtureManager,
    FixtureSession,
)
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
    def successful_results(self) -> list[TestResult]:
        return [result for result in self.results if result.passed]

    @property
    def failed_results(self) -> list[TestResult]:
        return [
            result for result in self.results
            if not result.passed and not result.skipped
        ]

    @property
    def skipped_results(self) -> list[TestResult]:
        return [result for result in self.results if result.skipped]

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
        fixture_session: FixtureSession | None = None,
    ):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Test suite name cannot be empty.")

        if not isinstance(agent, Agent):
            raise TypeError("agent must be an Agent instance.")

        if not isinstance(cases, list):
            raise TypeError("cases must be a list of TestCase instances.")

        if not all(isinstance(case, TestCase) for case in cases):
            raise TypeError(
                "Every item in cases must be a TestCase instance."
            )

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

        if fixture_session is not None and not isinstance(
            fixture_session, FixtureSession
        ):
            raise TypeError("fixture_session must be a FixtureSession.")

        self.name = name
        self.agent = agent
        self.cases = list(cases)
        self.runner = runner or TestRunner()
        self.setup = setup
        self.teardown = teardown
        self.fixtures = dict(fixtures or {})

        # Separate dynamic fixtures from ordinary static fixture values.
        self.dynamic_fixtures = {
            key: value
            for key, value in self.fixtures.items()
            if isinstance(value, Fixture)
        }

        self.static_fixtures = {
            key: value
            for key, value in self.fixtures.items()
            if not isinstance(value, Fixture)
        }

        self._owns_fixture_session = fixture_session is None

        self.fixture_manager = (
            FixtureManager(
                self.dynamic_fixtures,
                session=fixture_session,
            )
            if self.dynamic_fixtures
            else None
        )

        self._get_ordered_cases(self.cases)

    def _get_ordered_cases(
        self,
        cases: list[TestCase],
    ) -> list[TestCase]:
        """Return test cases in dependency order using topological sorting."""

        case_by_name = {case.name: case for case in cases}

        original_order = {
            case.name: index for index, case in enumerate(cases)
        }

        indegree = {case.name: 0 for case in cases}

        dependents: dict[str, list[str]] = {
            case.name: [] for case in cases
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

            ready.sort(key=original_order.get)

        if len(ordered_cases) != len(cases):
            raise ValueError(
                "Circular dependency detected between test cases."
            )

        return ordered_cases

    def _resolve_test_case(
        self,
        test_case: TestCase,
        function_cache: FixtureCache | None = None,
        *,
        asynchronous: bool = False,
    ) -> TestCase:
        """Resolve fixture values and substitute input placeholders."""

        resolved_fixtures = dict(self.static_fixtures)

        if self.fixture_manager is not None:
            if asynchronous:
                raise RuntimeError(
                    "Use _resolve_test_case_async for asynchronous resolution."
                )

            dynamic_values = self.fixture_manager.resolve_all(
                function_cache
            )
            resolved_fixtures.update(dynamic_values)

        try:
            resolved_input = test_case.input.format_map(resolved_fixtures)
        except KeyError as error:
            raise ValueError(
                f"Missing fixture: {error.args[0]}"
            ) from error

        return test_case.model_copy(
            update={"input": resolved_input}
        )

    async def _resolve_test_case_async(
        self,
        test_case: TestCase,
        function_cache: FixtureCache,
    ) -> TestCase:
        """Resolve fixtures asynchronously and substitute placeholders."""

        resolved_fixtures = dict(self.static_fixtures)

        if self.fixture_manager is not None:
            dynamic_values = (
                await self.fixture_manager.resolve_all_async(
                    function_cache
                )
            )
            resolved_fixtures.update(dynamic_values)

        try:
            resolved_input = test_case.input.format_map(resolved_fixtures)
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
            case for case in self.cases
            if requested_tags.intersection(case.tags)
        ]

    def _create_hook_failure_result(
        self,
        test_case: TestCase,
        stage: str,
        error: Exception,
    ) -> TestResult:
        """Create a failed result when a test hook or fixture fails."""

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
        stage: str = "Teardown",
    ) -> None:
        """Mark a test as failed if its cleanup fails."""

        teardown_error = (
            f"{stage} failed: {type(error).__name__}: {error}"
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
        """Execute one test case and clean up its function fixtures."""

        function_cache = FixtureCache()
        result = None
        stage = "Setup"

        try:
            # Resolve fixtures before entering the exception handler.
            # Configuration errors should propagate to the caller.
            resolved_case = self._resolve_test_case(
                test_case,
                function_cache,
            )

            try:
                if test_case.setup is not None:
                    self._run_sync_hook(test_case.setup, "test setup")

                stage = "Execution"

                result = self.runner.run(
                    self.agent,
                    resolved_case,
                )

            except Exception as error:  # noqa: BLE001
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
                    except Exception as error:  # noqa: BLE001
                        if result is None:
                            result = self._create_hook_failure_result(
                                test_case,
                                "Teardown",
                                error,
                            )
                        else:
                            self._append_teardown_error(result, error)

        finally:
            if self.fixture_manager is not None:
                self.fixture_manager.close_function(function_cache)

        return result

    
    async def _run_test_case_async(
        self,
        test_case: TestCase,
    ) -> TestResult:
        """Execute one test case and clean up its function fixtures."""

        function_cache = FixtureCache()
        result = None

        try:
            resolved_case = await self._resolve_test_case_async(
                test_case,
                function_cache,
            )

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

            except Exception as error:  # noqa: BLE001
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

                    except Exception as error:  # noqa: BLE001
                        if result is None:
                            result = self._create_hook_failure_result(
                                test_case,
                                "Teardown",
                                error,
                            )
                        else:
                            self._append_teardown_error(result, error)

        finally:
            if self.fixture_manager is not None:
                await self.fixture_manager.aclose_function(function_cache)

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
                "Skipped because dependency test(s) failed or were "
                f"skipped: {dependencies}"
            ),
            trace_id=None,
            skipped=True,
        )

    def _close_suite_fixtures_sync(self) -> None:
        """Clean up suite and internally owned session fixtures."""

        if self.fixture_manager is None:
            return

        errors = []

        try:
            self.fixture_manager.close_suite()
        except Exception as error:  # noqa: BLE001
            errors.append(error)

        if self._owns_fixture_session:
            try:
                self.fixture_manager.session.close()
            except Exception as error:  # noqa: BLE001
                errors.append(error)

        if errors:
            raise ExceptionGroup(
                "Suite fixture cleanup failed.",
                errors,
            )

    async def _close_suite_fixtures_async(self) -> None:
        """Asynchronously clean up suite and owned session fixtures."""

        if self.fixture_manager is None:
            return

        errors = []

        try:
            await self.fixture_manager.aclose_suite()
        except Exception as error:  # noqa: BLE001
            errors.append(error)

        if self._owns_fixture_session:
            try:
                await self.fixture_manager.session.aclose()
            except Exception as error:  # noqa: BLE001
                errors.append(error)

        if errors:
            raise ExceptionGroup(
                "Suite fixture cleanup failed.",
                errors,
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
            try:
                if self.teardown is not None:
                    self._run_sync_hook(self.teardown, "teardown")
            finally:
                self._close_suite_fixtures_sync()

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
            try:
                if self.teardown is not None:
                    teardown_result = self.teardown()

                    if inspect.isawaitable(teardown_result):
                        await teardown_result
            finally:
                await self._close_suite_fixtures_async()

        return SuiteResult(
            suite_name=self.name,
            results=results,
        )
