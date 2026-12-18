
import pytest

from agenttest import Agent
from agenttest.testing.case import TestCase
from agenttest.testing.suite import TestSuite


def test_suite_runs_multiple_test_cases():
    def agent_function(prompt: str) -> str:
        return f"Hello {prompt}"

    agent = Agent.from_callable(agent_function)

    cases = [
        TestCase(
            name="test_1",
            input="Alice",
            expected_output="Hello Alice",
        ),
        TestCase(
            name="test_2",
            input="Bob",
            expected_output="Hello Bob",
        ),
        TestCase(
            name="test_3",
            input="Charlie",
            expected_output="Hello Charlie",
        ),
    ]

    suite = TestSuite(
        name="Greeting Suite",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert result.suite_name == "Greeting Suite"
    assert result.total == 3
    assert result.passed == 3
    assert result.failed == 0
    assert result.pass_rate == 100.0


def test_suite_handles_failed_test_cases():
    def agent_function(prompt: str) -> str:
        return "Hello"

    agent = Agent.from_callable(agent_function)

    cases = [
        TestCase(
            name="passing_test",
            input="Hello",
            expected_output="Hello",
        ),
        TestCase(
            name="failing_test",
            input="Goodbye",
            expected_output="Goodbye",
        ),
    ]

    suite = TestSuite(
        name="Failure Suite",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert result.total == 2
    assert result.passed == 1
    assert result.failed == 1
    assert result.pass_rate == 50.0


def test_empty_suite():
    def agent_function(prompt: str) -> str:
        return "Hello"

    agent = Agent.from_callable(agent_function)

    suite = TestSuite(
        name="Empty Suite",
        agent=agent,
        cases=[],
    )

    result = suite.run()

    assert result.total == 0
    assert result.passed == 0
    assert result.failed == 0
    assert result.pass_rate == 0.0


@pytest.mark.asyncio
async def test_suite_runs_async_agent():
    async def agent_function(prompt: str) -> str:
        return f"Hello {prompt}"

    agent = Agent.from_callable(agent_function)

    cases = [
        TestCase(
            name="async_test_1",
            input="Alice",
            expected_output="Hello Alice",
        ),
        TestCase(
            name="async_test_2",
            input="Bob",
            expected_output="Hello Bob",
        ),
    ]

    suite = TestSuite(
        name="Async Suite",
        agent=agent,
        cases=cases,
    )

    result = await suite.run_async()

    assert result.total == 2
    assert result.passed == 2
    assert result.failed == 0
    assert result.pass_rate == 100.0


def test_suite_rejects_empty_name():
    agent = Agent.from_callable(lambda prompt: "Hello")

    with pytest.raises(ValueError):
        TestSuite(name=" ", agent=agent, cases=[])


def test_suite_rejects_invalid_agent():
    with pytest.raises(TypeError):
        TestSuite(name="Test Suite", agent="invalid", cases=[])


def test_suite_rejects_invalid_cases_type():
    agent = Agent.from_callable(lambda prompt: "Hello")

    with pytest.raises(TypeError):
        TestSuite(name="Test Suite", agent=agent, cases="invalid")


def test_suite_rejects_invalid_test_case():
    agent = Agent.from_callable(lambda prompt: "Hello")

    with pytest.raises(TypeError):
        TestSuite(name="Test Suite", agent=agent, cases=["invalid"])


def test_suite_returns_successful_and_failed_results():
    agent = Agent.from_callable(lambda prompt: "Hello")

    cases = [
        TestCase(
            name="passing_test",
            input="Hello",
            expected_output="Hello",
        ),
        TestCase(
            name="failing_test",
            input="Goodbye",
            expected_output="Goodbye",
        ),
    ]

    suite = TestSuite(
        name="Result Filtering Suite",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert len(result.successful_results) == 1
    assert len(result.failed_results) == 1
    assert result.failed_results[0].test_name == "failing_test"


def test_suite_failure_rate():
    agent = Agent.from_callable(lambda prompt: "Hello")

    cases = [
        TestCase(name="test_1", input="A", expected_output="Hello"),
        TestCase(name="test_2", input="B", expected_output="Wrong"),
    ]

    suite = TestSuite(
        name="Failure Rate Suite",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert result.failure_rate == 50.0


def test_suite_get_result_by_name():
    agent = Agent.from_callable(lambda prompt: "Hello")

    case = TestCase(
        name="greeting_test",
        input="Hello",
        expected_output="Hello",
    )

    suite = TestSuite(
        name="Lookup Suite",
        agent=agent,
        cases=[case],
    )

    result = suite.run()

    found = result.get_result("greeting_test")
    missing = result.get_result("unknown_test")

    assert found is not None
    assert found.passed is True
    assert missing is None


def test_suite_rejects_duplicate_test_names():
    agent = Agent.from_callable(lambda prompt: "Hello")

    cases = [
        TestCase(
            name="greeting_test",
            input="Hi",
            expected_output="Hello",
        ),
        TestCase(
            name="greeting_test",
            input="Hey",
            expected_output="Hello",
        ),
    ]

    with pytest.raises(ValueError, match="unique"):
        TestSuite(
            name="Greeting Suite",
            agent=agent,
            cases=cases,
        )
