from dataclasses import dataclass, field
from agenttest.testing.runner import TestResult
from agenttest.core.agent import Agent
from agenttest.testing.case import TestCase
from agenttest.testing.runner import TestRunner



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
        """Return all successful test results."""
        return [
            result for result in self.results
            if result.passed
        ]

    @property
    def failed_results(self) -> list[TestResult]:
        """Return all failed test results."""
        return [
            result for result in self.results
            if not result.passed
        ]

    @property
    def failure_rate(self) -> float:
        """Return the percentage of failed tests."""
        if self.total == 0:
            return 0.0

        return (self.failed / self.total) * 100

    def get_result(self, test_name: str) -> TestResult | None:
        """Retrieve a test result by its test name."""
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

        self.name = name
        self.agent = agent
        self.cases = list(cases)
        self.runner = runner or TestRunner()


    def run(self) -> SuiteResult:
        """Execute all test cases synchronously."""

        results = [
            self.runner.run(self.agent, test_case)
            for test_case in self.cases
        ]

        return SuiteResult(
            suite_name=self.name,
            results=results,
        )

    async def run_async(self) -> SuiteResult:
        """Execute all test cases asynchronously."""

        results = []

        for test_case in self.cases:
            result = await self.runner.run_async(
                self.agent,
                test_case,
            )
            results.append(result)

        return SuiteResult(
            suite_name=self.name,
            results=results,
        )
