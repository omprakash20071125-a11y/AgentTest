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

def test_parametrize_creates_multiple_test_cases():
    cases = [
        ("hello", "HELLO"),
        ("world", "WORLD"),
        ("python", "PYTHON"),
    ]

    test_cases = TestCase.parametrize(
        name="uppercase",
        cases=cases,
    )

    assert len(test_cases) == 3

    assert test_cases[0].name == "uppercase_1"
    assert test_cases[0].input == "hello"
    assert test_cases[0].expected_output == "HELLO"

    assert test_cases[1].name == "uppercase_2"
    assert test_cases[1].input == "world"
    assert test_cases[1].expected_output == "WORLD"

    assert test_cases[2].name == "uppercase_3"
    assert test_cases[2].input == "python"
    assert test_cases[2].expected_output == "PYTHON"


def test_parametrize_with_empty_cases():
    test_cases = TestCase.parametrize(
        name="empty_test",
        cases=[],
    )

    assert test_cases == []


def test_parametrize_creates_independent_test_cases():
    test_cases = TestCase.parametrize(
        name="independent",
        cases=[
            ("hello", "HELLO"),
            ("world", "WORLD"),
        ],
    )

    assert test_cases[0] is not test_cases[1]
    assert test_cases[0].name != test_cases[1].name

def test_parametrize_with_custom_assertions():
    from agenttest import ContainsAssertion

    cases = TestCase.parametrize(
        name="response",
        cases=[
            ("hello", "HELLO"),
            ("world", "WORLD"),
        ],
        assertions=[
            ContainsAssertion(expected="L"),
        ],
    )

    assert len(cases) == 2
    assert len(cases[0].assertions) == 1
    assert len(cases[1].assertions) == 1

    assert cases[0].assertions[0].evaluate("HELLO").passed is True
    assert cases[1].assertions[0].evaluate("WORLD").passed is True

def test_parametrize_creates_independent_assertion_lists():
    from agenttest import ContainsAssertion

    cases = TestCase.parametrize(
        name="response",
        cases=[
            ("hello", "HELLO"),
            ("world", "WORLD"),
        ],
        assertions=[
            ContainsAssertion(expected="L"),
        ],
    )

    assert cases[0].assertions is not cases[1].assertions

    cases[0].assertions.clear()

    assert len(cases[0].assertions) == 0
    assert len(cases[1].assertions) == 1

def test_parametrize_uses_default_equality_assertion():
    from agenttest import EqualsAssertion

    cases = TestCase.parametrize(
        name="response",
        cases=[
            ("hello", "HELLO"),
            ("world", "WORLD"),
        ],
    )

    assert isinstance(cases[0].get_assertions()[0], EqualsAssertion)
    assert isinstance(cases[1].get_assertions()[0], EqualsAssertion)

def test_parametrize_rejects_empty_name():
    with pytest.raises(ValueError, match="name cannot be empty"):
        TestCase.parametrize(
            name=" ",
            cases=[("hello", "HELLO")],
        )

def test_parametrize_rejects_non_list_cases():
    with pytest.raises(TypeError, match="cases must be a list"):
        TestCase.parametrize(
            name="uppercase",
            cases=("hello", "HELLO"),
        )

def test_parametrize_rejects_invalid_case_structure():
    with pytest.raises(ValueError, match="must be a tuple"):
        TestCase.parametrize(
            name="uppercase",
            cases=[
                ("hello", "HELLO"),
                ("world",),
            ],
        )

def test_parametrize_rejects_non_string_input():
    with pytest.raises(TypeError, match="must be a string"):
        TestCase.parametrize(
            name="uppercase",
            cases=[
                (123, "123"),
            ],
        )

def test_parametrize_rejects_invalid_assertions():
    with pytest.raises(TypeError, match="assertions must be a list"):
        TestCase.parametrize(
            name="uppercase",
            cases=[("hello", "HELLO")],
            assertions="invalid",
        )

def test_parametrize_rejects_non_assertion_objects():
    with pytest.raises(TypeError, match="Every item in assertions"):
        TestCase.parametrize(
            name="uppercase",
            cases=[("hello", "HELLO")],
            assertions=["invalid"],
        )


import pytest

from agenttest.testing.assertions import JSONPathAssertion


def test_json_path_root_key():
    assertion = JSONPathAssertion("$.name", "Rahul")

    result = assertion.evaluate('{"name": "Rahul"}')

    assert result.passed is True
    assert result.actual == "Rahul"


def test_json_path_nested_key():
    assertion = JSONPathAssertion("$.user.age", 22)

    result = assertion.evaluate(
        '{"user": {"name": "Rahul", "age": 22}}'
    )

    assert result.passed is True
    assert result.actual == 22


def test_json_path_array_index():
    assertion = JSONPathAssertion("$.skills[0]", "Python")

    result = assertion.evaluate(
        '{"skills": ["Python", "FastAPI"]}'
    )

    assert result.passed is True
    assert result.actual == "Python"


def test_json_path_nested_array_and_object():
    assertion = JSONPathAssertion("$.users[1].name", "Aman")

    result = assertion.evaluate(
        '{"users": [{"name": "Rahul"}, {"name": "Aman"}]}'
    )

    assert result.passed is True


def test_json_path_wrong_expected_value():
    assertion = JSONPathAssertion("$.user.age", 25)

    result = assertion.evaluate('{"user": {"age": 22}}')

    assert result.passed is False
    assert result.actual == 22


def test_json_path_missing_key():
    assertion = JSONPathAssertion("$.user.email", "test@example.com")

    result = assertion.evaluate('{"user": {"name": "Rahul"}}')

    assert result.passed is False
    assert "not found" in result.message


def test_json_path_invalid_json():
    assertion = JSONPathAssertion("$.name", "Rahul")

    result = assertion.evaluate("invalid json")

    assert result.passed is False


def test_json_path_invalid_path():
    with pytest.raises(ValueError):
        JSONPathAssertion("user.name", "Rahul")


from agenttest.testing.assertions import (
    AllOfAssertion,
    EqualsAssertion,
    GreaterThanAssertion,
    ContainsAssertion,
)


def test_all_of_assertion_passes():
    assertion = AllOfAssertion([
        ContainsAssertion("Rahul"),
        ContainsAssertion("Python"),
    ])

    result = assertion.evaluate("Rahul knows Python")

    assert result.passed is True
    assert "2 of 2" not in result.message


def test_all_of_assertion_fails():
    assertion = AllOfAssertion([
        ContainsAssertion("Rahul"),
        ContainsAssertion("Java"),
    ])

    result = assertion.evaluate("Rahul knows Python")

    assert result.passed is False
    assert "1 of 2 assertions passed" in result.message


def test_all_of_assertion_with_numeric_conditions():
    assertion = AllOfAssertion([
        GreaterThanAssertion(18),
        LessThanAssertion(30),
    ])

    result = assertion.evaluate(22)

    assert result.passed is True


def test_all_of_assertion_rejects_empty_list():
    with pytest.raises(ValueError):
        AllOfAssertion([])


def test_all_of_assertion_rejects_invalid_items():
    with pytest.raises(TypeError):
        AllOfAssertion([
            EqualsAssertion("Rahul"),
            "invalid",
        ])


from agenttest.testing.assertions import AnyOfAssertion


def test_any_of_assertion_passes_when_first_condition_passes():
    assertion = AnyOfAssertion([
        ContainsAssertion("Python"),
        ContainsAssertion("Java"),
    ])

    result = assertion.evaluate("I know Python")

    assert result.passed is True


def test_any_of_assertion_passes_when_second_condition_passes():
    assertion = AnyOfAssertion([
        ContainsAssertion("Python"),
        ContainsAssertion("Java"),
    ])

    result = assertion.evaluate("I know Java")

    assert result.passed is True


def test_any_of_assertion_fails_when_all_conditions_fail():
    assertion = AnyOfAssertion([
        ContainsAssertion("Python"),
        ContainsAssertion("Java"),
    ])

    result = assertion.evaluate("I know Rust")

    assert result.passed is False
    assert "All 2 assertions failed" in result.message


def test_any_of_assertion_rejects_empty_list():
    with pytest.raises(ValueError):
        AnyOfAssertion([])


def test_any_of_assertion_rejects_invalid_items():
    with pytest.raises(TypeError):
        AnyOfAssertion([
            ContainsAssertion("Python"),
            "invalid",
        ])


from agenttest.testing.assertions import NotAssertion


def test_not_assertion_passes_when_original_fails():
    assertion = NotAssertion(
        ContainsAssertion("error")
    )

    result = assertion.evaluate("Task completed successfully")

    assert result.passed is True


def test_not_assertion_fails_when_original_passes():
    assertion = NotAssertion(
        ContainsAssertion("error")
    )

    result = assertion.evaluate("An error occurred")

    assert result.passed is False


def test_not_assertion_rejects_invalid_assertion():
    with pytest.raises(TypeError):
        NotAssertion("invalid")
