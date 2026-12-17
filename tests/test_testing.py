
from agenttest.core.agent import Agent
from agenttest.testing.case import TestCase
from agenttest.testing.runner import TestRunner
import pytest



def test_test_runner_passes_when_output_matches():
    def support_agent(prompt: str):
        return "Hello! How can I help you?"

    agent = Agent.from_callable(support_agent)

    test_case = TestCase(
        name="greeting_test",
        input="Hello",
        expected_output="Hello! How can I help you?"
    )

    runner = TestRunner()
    result = runner.run(agent, test_case)

    assert result.passed is True
    assert result.actual_output == "Hello! How can I help you?"
    assert result.expected_output == "Hello! How can I help you?"


def test_test_runner_fails_when_output_does_not_match():
    def support_agent(prompt: str):
        return "I cannot help with that."

    agent = Agent.from_callable(support_agent)

    test_case = TestCase(
        name="greeting_test",
        input="Hello",
        expected_output="Hello! How can I help you?"
    )

    runner = TestRunner()
    result = runner.run(agent, test_case)

    assert result.passed is False


def test_test_runner_handles_agent_failure():
    def failing_agent(prompt: str):
        raise ValueError("Agent failed")

    agent = Agent.from_callable(failing_agent)

    test_case = TestCase(
        name="failure_test",
        input="Hello",
        expected_output="Hello"
    )

    runner = TestRunner()
    result = runner.run(agent, test_case)

    assert result.passed is False
    assert result.execution_error == "Agent failed"
    assert result.trace_id is not None

@pytest.mark.asyncio
async def test_test_runner_passes_async_agent():
    async def support_agent(prompt: str):
        return "Hello! How can I help you?"

    agent = Agent.from_callable(support_agent)

    test_case = TestCase(
        name="async_greeting_test",
        input="Hello",
        expected_output="Hello! How can I help you?"
    )

    runner = TestRunner()
    result = await runner.run_async(agent, test_case)

    assert result.passed is True
    assert result.actual_output == "Hello! How can I help you?"


@pytest.mark.asyncio
async def test_test_runner_handles_async_agent_failure():
    async def failing_agent(prompt: str):
        raise ValueError("Async agent failed")

    agent = Agent.from_callable(failing_agent)

    test_case = TestCase(
        name="async_failure_test",
        input="Hello",
        expected_output="Hello"
    )

    runner = TestRunner()
    result = await runner.run_async(agent, test_case)

    assert result.passed is False
    assert result.execution_error == "Async agent failed"
    assert result.trace_id is not None

from agenttest.testing.assertions import (
    EqualsAssertion,
    ContainsAssertion,
    NotContainsAssertion,
)



def test_equals_assertion():
    assertion = EqualsAssertion("Hello")

    result = assertion.evaluate("Hello")

    assert result.passed is True
    assert result.expected == "Hello"
    assert result.actual == "Hello"
    assert result.message == "Output matches expected value"


def test_contains_assertion():
    assertion = ContainsAssertion("Hello")

    result = assertion.evaluate("Hello there!")

    assert result.passed is True
    assert result.expected == "Hello"
    assert result.actual == "Hello there!"
    assert result.message == "Output contains 'Hello'"


def test_not_contains_assertion():
    assertion = NotContainsAssertion("Goodbye")

    result = assertion.evaluate("Hello there!")

    assert result.passed is True
    assert result.expected == "Goodbye"
    assert result.actual == "Hello there!"
    assert result.message == "Output does not contain 'Goodbye'"
