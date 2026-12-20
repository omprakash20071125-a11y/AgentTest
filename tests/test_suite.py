
import pytest

from agenttest import Agent
from agenttest.testing.case import TestCase
from agenttest.testing.suite import TestSuite
from agenttest import (
    Agent,
    TestCase,
    TestSuite,
    TypeAssertion,
    LengthAssertion,
    CustomAssertion,
)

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

def test_suite_runs_multiple_assertions_for_one_agent_output():
    def my_agent(prompt: str):
        return {
            "answer": "Python is a programming language",
            "confidence": 0.95,
        }

    agent = Agent.from_callable(my_agent)

    test_case = TestCase(
        name="multiple_assertions_test",
        input="What is Python?",
        assertions=[
            TypeAssertion(expected_type=dict),
            LengthAssertion(expected_length=2),
            CustomAssertion(
                check=lambda output: bool(output["answer"]),
                description="Answer must not be empty",
            ),
        ],
    )

    suite = TestSuite(
        name="assertion_integration_suite",
        agent=agent,
        cases=[test_case],
    )

    result = suite.run()

    assert result.total == 1
    assert result.passed == 1
    assert result.failed == 0

    test_result = result.results[0]

    assert test_result.passed is True
    assert len(test_result.assertion_results) == 3
    assert all(
        assertion_result.passed
        for assertion_result in test_result.assertion_results
    )

def test_suite_handles_partial_assertion_failures():
    def my_agent(prompt: str):
        return {
            "answer": "Python is a programming language",
            "confidence": 0.95,
        }

    agent = Agent.from_callable(my_agent)

    test_case = TestCase(
        name="partial_failure_test",
        input="What is Python?",
        assertions=[
            TypeAssertion(expected_type=dict),
            LengthAssertion(expected_length=3),
            CustomAssertion(
                check=lambda output: bool(output["answer"]),
                description="Answer must not be empty",
            ),
        ],
    )

    suite = TestSuite(
        name="partial_failure_suite",
        agent=agent,
        cases=[test_case],
    )

    result = suite.run()

    assert result.total == 1
    assert result.passed == 0
    assert result.failed == 1

    test_result = result.results[0]

    assert test_result.passed is False
    assert len(test_result.assertion_results) == 3

    assert test_result.assertion_results[0].passed is True
    assert test_result.assertion_results[1].passed is False
    assert test_result.assertion_results[2].passed is True

def test_suite_runs_parameterized_test_cases():
    def uppercase_agent(prompt: str) -> str:
        return prompt.upper()

    agent = Agent.from_callable(
        runner=uppercase_agent,
        name="uppercase_agent",
    )

    cases = TestCase.parametrize(
        name="uppercase",
        cases=[
            ("hello", "HELLO"),
            ("world", "WORLD"),
            ("python", "PYTHON"),
        ],
    )

    suite = TestSuite(
        name="parameterized_suite",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert result.suite_name == "parameterized_suite"
    assert result.total == 3
    assert result.passed == 3
    assert result.failed == 0
    assert result.pass_rate == 100.0

    assert result.get_result("uppercase_1").passed is True
    assert result.get_result("uppercase_2").passed is True
    assert result.get_result("uppercase_3").passed is True

def test_suite_setup_and_teardown():
    execution_order = []

    def setup():
        execution_order.append("setup")

    def teardown():
        execution_order.append("teardown")

    def agent_runner(prompt):
        execution_order.append("agent")
        return "Hello"

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(
            name="test_1",
            input="Hello",
            expected_output="Hello",
        ),
        TestCase(
            name="test_2",
            input="Hi",
            expected_output="Hello",
        ),
    ]

    suite = TestSuite(
        name="hook_test",
        agent=agent,
        cases=cases,
        setup=setup,
        teardown=teardown,
    )

    result = suite.run()

    assert result.total == 2
    assert result.passed == 2

    assert execution_order == [
        "setup",
        "agent",
        "agent",
        "teardown",
    ]

def test_suite_teardown_runs_when_setup_fails():
    teardown_called = False

    def setup():
        raise RuntimeError("Setup failed")

    def teardown():
        nonlocal teardown_called
        teardown_called = True

    agent = Agent.from_callable(lambda prompt: "Hello")

    suite = TestSuite(
        name="setup_failure_test",
        agent=agent,
        cases=[],
        setup=setup,
        teardown=teardown,
    )

    with pytest.raises(RuntimeError, match="Setup failed"):
        suite.run()

    assert teardown_called is True

@pytest.mark.asyncio
async def test_suite_async_setup_and_teardown():
    execution_order = []

    async def setup():
        execution_order.append("setup")

    async def teardown():
        execution_order.append("teardown")

    def agent_runner(prompt):
        execution_order.append("agent")
        return "Hello"

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(
            name="test_1",
            input="Hello",
            expected_output="Hello",
        )
    ]

    suite = TestSuite(
        name="async_hook_test",
        agent=agent,
        cases=cases,
        setup=setup,
        teardown=teardown,
    )

    result = await suite.run_async()

    assert result.passed == 1
    assert execution_order == [
        "setup",
        "agent",
        "teardown",
    ]

def test_sync_run_rejects_async_setup():
    async def setup():
        pass

    agent = Agent.from_callable(lambda prompt: "Hello")

    suite = TestSuite(
        name="async_setup",
        agent=agent,
        cases=[],
        setup=setup,
    )

    with pytest.raises(TypeError, match="Use run_async"):
        suite.run()

def test_sync_run_rejects_async_teardown():
    async def teardown():
        pass

    agent = Agent.from_callable(lambda prompt: "Hello")

    suite = TestSuite(
        name="async_teardown",
        agent=agent,
        cases=[],
        teardown=teardown,
    )

    with pytest.raises(TypeError, match="Use run_async"):
        suite.run()

def test_suite_resolves_fixtures():
    received_inputs = []

    def agent_runner(prompt):
        received_inputs.append(prompt)
        return "Hello Alice"

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(
            name="greeting",
            input="Hello {username}",
            expected_output="Hello Alice",
        )
    ]

    suite = TestSuite(
        name="fixture_test",
        agent=agent,
        cases=cases,
        fixtures={"username": "Alice"},
    )

    result = suite.run()

    assert result.passed == 1
    assert received_inputs == ["Hello Alice"]

def test_suite_reuses_fixtures():
    received_inputs = []

    def agent_runner(prompt):
        received_inputs.append(prompt)
        return prompt

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(name="first", input="Hello {name}", expected_output="Hello Alice"),
        TestCase(name="second", input="Welcome {name}", expected_output="Welcome Alice"),
    ]

    suite = TestSuite(
        name="shared_fixture_test",
        agent=agent,
        cases=cases,
        fixtures={"name": "Alice"},
    )

    result = suite.run()

    assert result.passed == 2
    assert received_inputs == ["Hello Alice", "Welcome Alice"]

def test_suite_rejects_missing_fixture():
    agent = Agent.from_callable(lambda prompt: prompt)

    cases = [
        TestCase(
            name="missing",
            input="Hello {username}",
            expected_output="Hello Alice",
        )
    ]

    suite = TestSuite(
        name="missing_fixture_test",
        agent=agent,
        cases=cases,
    )

    with pytest.raises(ValueError, match="Missing fixture"):
        suite.run()

def test_suite_rejects_invalid_fixtures():
    agent = Agent.from_callable(lambda prompt: prompt)

    with pytest.raises(TypeError, match="fixtures must be a dictionary"):
        TestSuite(
            name="invalid_fixture_test",
            agent=agent,
            cases=[],
            fixtures=["Alice"],
        )

def test_suite_filters_by_tag():
    agent = Agent.from_callable(lambda prompt: prompt)

    cases = [
        TestCase(name="test_1", input="A", expected_output="A", tags=["smoke"]),
        TestCase(name="test_2", input="B", expected_output="B", tags=["slow"]),
        TestCase(name="test_3", input="C", expected_output="C", tags=["smoke"]),
    ]

    suite = TestSuite(
        name="tag_test",
        agent=agent,
        cases=cases,
    )

    result = suite.run(tags=["smoke"])

    assert result.total == 2
    assert result.passed == 2

def test_suite_filters_by_multiple_tags():
    agent = Agent.from_callable(lambda prompt: prompt)

    cases = [
        TestCase(name="test_1", input="A", expected_output="A", tags=["smoke"]),
        TestCase(name="test_2", input="B", expected_output="B", tags=["critical"]),
        TestCase(name="test_3", input="C", expected_output="C", tags=["slow"]),
    ]

    suite = TestSuite(
        name="multi_tag_test",
        agent=agent,
        cases=cases,
    )

    result = suite.run(tags=["smoke", "critical"])

    assert result.total == 2

def test_suite_runs_all_cases_without_tag_filter():
    agent = Agent.from_callable(lambda prompt: prompt)

    cases = [
        TestCase(name="test_1", input="A", expected_output="A"),
        TestCase(name="test_2", input="B", expected_output="B"),
    ]

    suite = TestSuite(
        name="all_cases_test",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert result.total == 2

def test_suite_rejects_empty_tag_filter():
    agent = Agent.from_callable(lambda prompt: prompt)

    suite = TestSuite(
        name="invalid_tag_test",
        agent=agent,
        cases=[],
    )

    with pytest.raises(ValueError, match="At least one tag"):
        suite.run(tags=[])

def test_test_case_supports_setup_and_teardown():
    setup_called = []
    teardown_called = []

    case = TestCase(
        name="hook_test",
        input="Hello",
        expected_output="Hello",
        setup=lambda: setup_called.append(True),
        teardown=lambda: teardown_called.append(True),
    )

    assert callable(case.setup)
    assert callable(case.teardown)