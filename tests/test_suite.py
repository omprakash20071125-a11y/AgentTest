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

from agenttest.testing.fixtures import Fixture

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

def test_per_test_setup_and_teardown_execute():
    calls = []

    case = TestCase(
        name="hook_test",
        input="Hello",
        expected_output="Hello",
        setup=lambda: calls.append("setup"),
        teardown=lambda: calls.append("teardown"),
    )

    suite = TestSuite(
        name="hook_suite",
        agent=Agent.from_callable(lambda prompt: prompt),
        cases=[case],
    )

    result = suite.run()

    assert result.passed == 1
    assert calls == ["setup", "teardown"]

def test_per_test_setup_failure_prevents_execution():
    executed = []

    def failing_setup():
        raise RuntimeError("Setup failed")

    case = TestCase(
        name="setup_failure",
        input="Hello",
        expected_output="Hello",
        setup=failing_setup,
    )

    suite = TestSuite(
        name="setup_failure_suite",
        agent=Agent.from_callable(
            lambda prompt: executed.append(prompt)
        ),
        cases=[case],
    )

    result = suite.run()

    assert result.failed == 1
    assert executed == []
    assert "Setup failed" in result.results[0].execution_error

def test_per_test_teardown_runs_after_execution_failure():
    calls = []

    def failing_agent(prompt):
        raise RuntimeError("Agent failed")

    case = TestCase(
        name="agent_failure",
        input="Hello",
        expected_output="Hello",
        teardown=lambda: calls.append("teardown"),
    )

    suite = TestSuite(
        name="agent_failure_suite",
        agent=Agent.from_callable(failing_agent),
        cases=[case],
    )

    result = suite.run()

    assert result.failed == 1
    assert calls == ["teardown"]

def test_per_test_teardown_failure_marks_test_failed():
    def failing_teardown():
        raise RuntimeError("Cleanup failed")

    case = TestCase(
        name="teardown_failure",
        input="Hello",
        expected_output="Hello",
        teardown=failing_teardown,
    )

    suite = TestSuite(
        name="teardown_failure_suite",
        agent=Agent.from_callable(lambda prompt: prompt),
        cases=[case],
    )

    result = suite.run()

    assert result.failed == 1
    assert "Cleanup failed" in result.results[0].execution_error

import pytest


@pytest.mark.asyncio
async def test_async_per_test_setup_and_teardown():
    calls = []

    async def setup():
        calls.append("setup")

    async def teardown():
        calls.append("teardown")

    case = TestCase(
        name="async_hook_test",
        input="Hello",
        expected_output="Hello",
        setup=setup,
        teardown=teardown,
    )

    suite = TestSuite(
        name="async_hook_suite",
        agent=Agent.from_callable(lambda prompt: prompt),
        cases=[case],
    )

    result = await suite.run_async()

    assert result.passed == 1
    assert calls == ["setup", "teardown"]

def test_test_case_supports_dependencies():
    case = TestCase(
        name="get_profile",
        input="Get profile",
        expected_output="Profile",
        depends_on=["login_user"],
    )

    assert case.depends_on == ["login_user"]


def test_test_case_dependencies_default_to_empty():
    case = TestCase(
        name="basic_test",
        input="Hello",
        expected_output="Hello",
    )

    assert case.depends_on == []


def test_test_case_rejects_duplicate_dependencies():
    with pytest.raises(ValueError, match="Dependencies must be unique"):
        TestCase(
            name="get_profile",
            input="Get profile",
            depends_on=["login_user", "login_user"],
        )


def test_test_case_rejects_empty_dependency():
    with pytest.raises(ValueError, match="non-empty string"):
        TestCase(
            name="get_profile",
            input="Get profile",
            depends_on=[""],
        )

def test_suite_accepts_valid_dependencies():
    cases = [
        TestCase(
            name="create_user",
            input="Create user",
            expected_output="Created",
        ),
        TestCase(
            name="login_user",
            input="Login",
            expected_output="Logged in",
            depends_on=["create_user"],
        ),
    ]

    suite = TestSuite(
        name="user_suite",
        agent=Agent.from_callable(lambda prompt: prompt),
        cases=cases,
    )

    assert len(suite.cases) == 2


def test_suite_rejects_unknown_dependency():
    cases = [
        TestCase(
            name="login_user",
            input="Login",
            expected_output="Logged in",
            depends_on=["create_user"],
        ),
    ]

    with pytest.raises(ValueError, match="unknown test case"):
        TestSuite(
            name="user_suite",
            agent=Agent.from_callable(lambda prompt: prompt),
            cases=cases,
        )


def test_suite_rejects_self_dependency():
    cases = [
        TestCase(
            name="login_user",
            input="Login",
            expected_output="Logged in",
            depends_on=["login_user"],
        ),
    ]

    with pytest.raises(ValueError, match="cannot depend on itself"):
        TestSuite(
            name="user_suite",
            agent=Agent.from_callable(lambda prompt: prompt),
            cases=cases,
        )


def test_suite_executes_cases_in_dependency_order():
    execution_order = []

    def agent_runner(prompt):
        execution_order.append(prompt)
        return f"Completed: {prompt}"

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(
            name="payment",
            input="payment",
            depends_on=["register"],
        ),
        TestCase(
            name="register",
            input="register",
            depends_on=["login"],
        ),
        TestCase(
            name="login",
            input="login",
        ),
    ]

    suite = TestSuite(
        name="dependency_suite",
        agent=agent,
        cases=cases,
    )

    suite.run()

    assert execution_order == [
        "login",
        "register",
        "payment",
    ]


def test_suite_preserves_order_for_independent_cases():
    execution_order = []

    def agent_runner(prompt):
        execution_order.append(prompt)
        return prompt

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(name="first", input="first"),
        TestCase(name="second", input="second"),
        TestCase(name="third", input="third"),
    ]

    suite = TestSuite(
        name="independent_suite",
        agent=agent,
        cases=cases,
    )

    suite.run()

    assert execution_order == [
        "first",
        "second",
        "third",
    ]


def test_suite_rejects_circular_dependencies():
    agent = Agent.from_callable(lambda prompt: prompt)

    cases = [
        TestCase(
            name="case_a",
            input="A",
            depends_on=["case_b"],
        ),
        TestCase(
            name="case_b",
            input="B",
            depends_on=["case_a"],
        ),
    ]

    with pytest.raises(ValueError, match="Circular dependency"):
        TestSuite(
            name="circular_suite",
            agent=agent,
            cases=cases,
        )


def test_suite_skips_dependent_cases_when_dependency_fails():
    execution_order = []

    def agent_runner(prompt):
        execution_order.append(prompt)

        if prompt == "login":
            raise RuntimeError("Login failed")

        return prompt

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(
            name="payment",
            input="payment",
            depends_on=["register"],
        ),
        TestCase(
            name="register",
            input="register",
            depends_on=["login"],
        ),
        TestCase(
            name="login",
            input="login",
        ),
        TestCase(
            name="independent",
            input="independent",
        ),
    ]

    suite = TestSuite(
        name="failure_propagation",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert execution_order == ["login", "independent"]

    assert result.get_result("login").passed is False
    assert result.get_result("register").skipped is True
    assert result.get_result("payment").skipped is True
    assert result.get_result("independent").passed is True

    assert result.skipped == 2
    assert result.failed == 1
    assert result.passed == 1


def test_suite_does_not_skip_independent_cases():
    execution_order = []

    def agent_runner(prompt):
        execution_order.append(prompt)

        if prompt == "first":
            raise RuntimeError("First failed")

        return prompt

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(name="first", input="first"),
        TestCase(name="second", input="second"),
    ]

    suite = TestSuite(
        name="independent_cases",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert execution_order == ["first", "second"]
    assert result.skipped == 0
    assert result.failed == 1
    assert result.passed == 1


import pytest


@pytest.mark.asyncio
async def test_async_dependency_failure_propagation():
    execution_order = []

    async def agent_runner(prompt):
        execution_order.append(prompt)

        if prompt == "login":
            raise RuntimeError("Login failed")

        return prompt

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(name="login", input="login"),
        TestCase(
            name="register",
            input="register",
            expected_output="register",
            depends_on=["login"],
        ),
        TestCase(
            name="payment",
            input="payment",
            expected_output="payment",
            depends_on=["register"],
        ),
        TestCase(
            name="independent",
            input="independent",
            expected_output="independent",
        ),
    ]

    suite = TestSuite(
        name="async_failure_propagation",
        agent=agent,
        cases=cases,
    )

    result = await suite.run_async()

    assert execution_order == ["login", "independent"]
    assert result.get_result("login").passed is False
    assert result.get_result("register").skipped is True
    assert result.get_result("payment").skipped is True
    assert result.get_result("independent").passed is True


def test_multiple_dependencies_with_one_failure():
    execution_order = []

    def agent_runner(prompt):
        execution_order.append(prompt)

        if prompt == "first":
            raise RuntimeError("First failed")

        return prompt

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(name="first", input="first"),
        TestCase(
            name="second",
            input="second",
            expected_output="second",
        ),
        TestCase(
            name="combined",
            input="combined",
            expected_output="combined",
            depends_on=["first", "second"],
        ),
    ]

    suite = TestSuite(
        name="multiple_dependencies",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert execution_order == ["first", "second"]
    assert result.get_result("first").passed is False
    assert result.get_result("second").passed is True
    assert result.get_result("combined").skipped is True


def test_independent_chain_continues_after_dependency_failure():
    execution_order = []

    def agent_runner(prompt):
        execution_order.append(prompt)

        if prompt == "first":
            raise RuntimeError("First failed")

        return prompt

    agent = Agent.from_callable(agent_runner)

    cases = [
        TestCase(name="first", input="first"),
        TestCase(
            name="dependent",
            input="dependent",
            depends_on=["first"],
        ),
        TestCase(
            name="independent",
            input="independent",
            expected_output="independent",
        ),
        TestCase(
            name="independent_child",
            input="independent_child",
            expected_output="independent_child",
            depends_on=["independent"],
        ),
    ]

    suite = TestSuite(
        name="independent_chain",
        agent=agent,
        cases=cases,
    )

    result = suite.run()

    assert execution_order == [
        "first",
        "independent",
        "independent_child",
    ]

    assert result.get_result("dependent").skipped is True
    assert result.get_result("independent").passed is True
    assert result.get_result("independent_child").passed is True

def test_suite_recreates_function_scoped_fixtures():
    calls = []

    agent = Agent.from_callable(lambda prompt: prompt)

    suite = TestSuite(
        name="function_fixture_scope",
        agent=agent,
        cases=[
            TestCase(name="test_one", input="{resource}"),
            TestCase(name="test_two", input="{resource}"),
        ],
        fixtures={
            "resource": Fixture(
                provider=lambda: calls.append("created") or "value",
                scope="function",
            )
        },
    )

    result = suite.run()

    assert result.passed == 2
    assert len(calls) == 2

def test_suite_reuses_suite_scoped_fixtures():
    calls = []

    agent = Agent.from_callable(lambda prompt: prompt)

    suite = TestSuite(
        name="suite_fixture_scope",
        agent=agent,
        cases=[
            TestCase(name="test_one", input="{resource}"),
            TestCase(name="test_two", input="{resource}"),
        ],
        fixtures={
            "resource": Fixture(
                provider=lambda: calls.append("created") or "shared",
                scope="suite",
            )
        },
    )

    result = suite.run()

    assert result.passed == 2
    assert len(calls) == 1

def test_suite_cleans_up_suite_scoped_fixtures():
    events = []

    agent = Agent.from_callable(lambda prompt: prompt)

    suite = TestSuite(
        name="fixture_cleanup",
        agent=agent,
        cases=[
            TestCase(name="test_one", input="{resource}"),
        ],
        fixtures={
            "resource": Fixture(
                provider=lambda: "database",
                scope="suite",
                teardown=lambda value: events.append(f"closed_{value}"),
            )
        },
    )

    suite.run()

    assert events == ["closed_database"]

@pytest.mark.asyncio
async def test_suite_resolves_async_fixtures():
    async def create_database():
        return "async_database"

    agent = Agent.from_callable(lambda prompt: prompt)

    suite = TestSuite(
        name="async_fixture_test",
        agent=agent,
        cases=[
            TestCase(
                name="test_database",
                input="Connected to {database}",
                expected_output="Connected to async_database",
            )
        ],
        fixtures={
            "database": Fixture(
                provider=create_database,
                scope="function",
            )
        },
    )

    result = await suite.run_async()

    assert result.passed == 1
    assert result.failed == 0