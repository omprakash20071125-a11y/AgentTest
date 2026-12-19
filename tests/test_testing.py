from agenttest.core.agent import Agent
from agenttest.testing.case import TestCase
from agenttest.testing.runner import TestRunner
import pytest
from agenttest.testing.assertions import RegexAssertion,JSONAssertion,PydanticModelAssertion,NumericAssertion,ApproximateAssertion,TypeAssertion,LengthAssertion,EmptyAssertion,NotEmptyAssertion,GreaterThanAssertion,LessThanAssertion,CustomAssertion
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

def test_type_assertion_passes():
    assertion = TypeAssertion(expected_type=str)

    result = assertion.evaluate("Hello")

    assert result.passed is True
    assert result.expected == "str"
    assert result.actual == "str"


def test_type_assertion_fails():
    assertion = TypeAssertion(expected_type=str)

    result = assertion.evaluate(123)

    assert result.passed is False
    assert result.expected == "str"
    assert result.actual == "int"

def test_length_assertion_passes():
    assertion = LengthAssertion(expected_length=5)

    result = assertion.evaluate("Hello")

    assert result.passed is True
    assert result.expected == 5
    assert result.actual == 5


def test_length_assertion_fails():
    assertion = LengthAssertion(expected_length=3)

    result = assertion.evaluate([1, 2])

    assert result.passed is False
    assert result.expected == 3
    assert result.actual == 2


def test_length_assertion_fails_for_non_sized_output():
    assertion = LengthAssertion(expected_length=5)

    result = assertion.evaluate(123)

    assert result.passed is False
    assert result.expected == 5
    assert result.actual is None


def test_length_assertion_rejects_negative_length():
    with pytest.raises(ValueError):
        LengthAssertion(expected_length=-1)

def test_empty_assertion_passes_for_string():
    assertion = EmptyAssertion()

    result = assertion.evaluate("")

    assert result.passed is True
    assert result.expected == "empty"
    assert result.actual == ""


def test_empty_assertion_passes_for_list():
    assertion = EmptyAssertion()

    result = assertion.evaluate([])

    assert result.passed is True


def test_empty_assertion_passes_for_dict():
    assertion = EmptyAssertion()

    result = assertion.evaluate({})

    assert result.passed is True


def test_empty_assertion_fails_for_nonempty_output():
    assertion = EmptyAssertion()

    result = assertion.evaluate("Hello")

    assert result.passed is False


def test_empty_assertion_fails_for_non_sized_output():
    assertion = EmptyAssertion()

    result = assertion.evaluate(123)

    assert result.passed is False

def test_not_empty_assertion_passes_for_string():
    assertion = NotEmptyAssertion()

    result = assertion.evaluate("Hello")

    assert result.passed is True
    assert result.expected == "non-empty"
    assert result.actual == "Hello"


def test_not_empty_assertion_passes_for_list():
    assertion = NotEmptyAssertion()

    result = assertion.evaluate([1, 2, 3])

    assert result.passed is True


def test_not_empty_assertion_passes_for_dict():
    assertion = NotEmptyAssertion()

    result = assertion.evaluate({"name": "Agent"})

    assert result.passed is True


def test_not_empty_assertion_fails_for_empty_string():
    assertion = NotEmptyAssertion()

    result = assertion.evaluate("")

    assert result.passed is False


def test_not_empty_assertion_fails_for_non_sized_output():
    assertion = NotEmptyAssertion()

    result = assertion.evaluate(123)

    assert result.passed is False

def test_greater_than_assertion_passes():
    assertion = GreaterThanAssertion(expected=0.7)

    result = assertion.evaluate(0.9)

    assert result.passed is True
    assert result.expected == "> 0.7"
    assert result.actual == 0.9


def test_greater_than_assertion_fails_when_equal():
    assertion = GreaterThanAssertion(expected=0.7)

    result = assertion.evaluate(0.7)

    assert result.passed is False


def test_greater_than_assertion_fails_when_smaller():
    assertion = GreaterThanAssertion(expected=0.7)

    result = assertion.evaluate(0.5)

    assert result.passed is False


def test_greater_than_assertion_fails_for_string():
    assertion = GreaterThanAssertion(expected=0.7)

    result = assertion.evaluate("0.9")

    assert result.passed is False


def test_greater_than_assertion_rejects_boolean_expected():
    with pytest.raises(TypeError):
        GreaterThanAssertion(expected=True)

def test_less_than_assertion_passes():
    assertion = LessThanAssertion(expected=2.0)

    result = assertion.evaluate(1.5)

    assert result.passed is True
    assert result.expected == "< 2.0"
    assert result.actual == 1.5


def test_less_than_assertion_fails_when_equal():
    assertion = LessThanAssertion(expected=2.0)

    result = assertion.evaluate(2.0)

    assert result.passed is False


def test_less_than_assertion_fails_when_greater():
    assertion = LessThanAssertion(expected=2.0)

    result = assertion.evaluate(2.5)

    assert result.passed is False


def test_less_than_assertion_fails_for_string():
    assertion = LessThanAssertion(expected=2.0)

    result = assertion.evaluate("1.5")

    assert result.passed is False


def test_less_than_assertion_rejects_boolean_expected():
    with pytest.raises(TypeError):
        LessThanAssertion(expected=True)

def test_custom_assertion_passes():
    assertion = CustomAssertion(
        check=lambda output: output > 10,
        description="Output must be greater than 10",
    )

    result = assertion.evaluate(15)

    assert result.passed is True
    assert result.expected == "Output must be greater than 10"
    assert result.actual == 15


def test_custom_assertion_fails():
    assertion = CustomAssertion(
        check=lambda output: output > 10,
        description="Output must be greater than 10",
    )

    result = assertion.evaluate(5)

    assert result.passed is False


def test_custom_assertion_rejects_non_callable():
    with pytest.raises(TypeError):
        CustomAssertion(check="not a function")


def test_custom_assertion_uses_default_description():
    assertion = CustomAssertion(check=lambda output: output == "Hello")

    result = assertion.evaluate("Hello")

    assert result.passed is True
    assert result.expected == "Custom assertion"

def test_custom_assertion_handles_exception():
    def faulty_check(output):
        return output["confidence"] > 0.8

    assertion = CustomAssertion(
        check=faulty_check,
        description="Confidence must be greater than 0.8",
    )

    result = assertion.evaluate("invalid output")

    assert result.passed is False
    assert "raised an exception" in result.message.lower()
    assert "typeerror" in result.message.lower()