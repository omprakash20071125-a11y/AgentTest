from agenttest.core.agent import Agent
from agenttest.testing.case import TestCase
from agenttest.testing.runner import TestRunner
import pytest
from agenttest.testing.assertions import RegexAssertion,JSONAssertion,PydanticModelAssertion,NumericAssertion,ApproximateAssertion
from pydantic import BaseModel



# testing pydantic model
class UserResponse(BaseModel):
    name: str
    age: int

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

def test_regex_assertion_passes():
    assertion = RegexAssertion(pattern=r"ORD-\d+")

    result = assertion.evaluate("Your order ID is ORD-12345")

    assert result.passed is True


def test_regex_assertion_fails():
    assertion = RegexAssertion(pattern=r"ORD-\d+")

    result = assertion.evaluate("Your order ID is ABC-123")

    assert result.passed is False


def test_regex_assertion_with_non_string_output():
    assertion = RegexAssertion(pattern=r"ORD-\d+")

    result = assertion.evaluate(12345)

    assert result.passed is False

def test_json_assertion_passes():
    assertion = JSONAssertion()

    result = assertion.evaluate('{"name": "John", "age": 25}')

    assert result.passed is True


def test_json_assertion_fails_for_invalid_json():
    assertion = JSONAssertion()

    result = assertion.evaluate('{name: John, age: 25}')

    assert result.passed is False


def test_json_assertion_fails_for_non_string_output():
    assertion = JSONAssertion()

    result = assertion.evaluate({"name": "John"})

    assert result.passed is False

def test_pydantic_model_assertion_passes():
    assertion = PydanticModelAssertion(UserResponse)

    result = assertion.evaluate(
        '{"name": "John", "age": 25}'
    )

    assert result.passed is True


def test_pydantic_model_assertion_fails_for_wrong_type():
    assertion = PydanticModelAssertion(UserResponse)

    result = assertion.evaluate(
        '{"name": "John", "age": "twenty-five"}'
    )

    assert result.passed is False


def test_pydantic_model_assertion_fails_for_missing_field():
    assertion = PydanticModelAssertion(UserResponse)

    result = assertion.evaluate(
        '{"name": "John"}'
    )

    assert result.passed is False

def test_numeric_assertion_passes():
    assertion = NumericAssertion(minimum=0.8, maximum=1.0)

    result = assertion.evaluate(0.92)

    assert result.passed is True


def test_numeric_assertion_fails_below_minimum():
    assertion = NumericAssertion(minimum=0.8, maximum=1.0)

    result = assertion.evaluate(0.75)

    assert result.passed is False


def test_numeric_assertion_fails_above_maximum():
    assertion = NumericAssertion(minimum=0.8, maximum=1.0)

    result = assertion.evaluate(1.2)

    assert result.passed is False


def test_numeric_assertion_accepts_minimum_only():
    assertion = NumericAssertion(minimum=10)

    result = assertion.evaluate(15)

    assert result.passed is True


def test_numeric_assertion_rejects_boolean():
    assertion = NumericAssertion(minimum=0, maximum=1)

    result = assertion.evaluate(True)

    assert result.passed is False


def test_numeric_assertion_rejects_invalid_range():
    try:
        NumericAssertion(minimum=10, maximum=5)
        assert False, "Expected ValueError"
    except ValueError:
        pass

def test_approximate_assertion_passes():
    assertion = ApproximateAssertion(expected=0.90, tolerance=0.01)

    result = assertion.evaluate(0.899)

    assert result.passed is True


def test_approximate_assertion_passes_at_boundary():
    assertion = ApproximateAssertion(expected=0.90, tolerance=0.01)

    result = assertion.evaluate(0.91)

    assert result.passed is True


def test_approximate_assertion_fails():
    assertion = ApproximateAssertion(expected=0.90, tolerance=0.01)

    result = assertion.evaluate(0.95)

    assert result.passed is False


def test_approximate_assertion_rejects_non_numeric():
    assertion = ApproximateAssertion(expected=0.90)

    result = assertion.evaluate("0.90")

    assert result.passed is False


def test_approximate_assertion_rejects_negative_tolerance():
    try:
        ApproximateAssertion(expected=0.90, tolerance=-0.01)
        assert False, "Expected ValueError"
    except ValueError:
        pass