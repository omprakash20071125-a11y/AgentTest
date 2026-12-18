from dataclasses import dataclass
from pydantic import BaseModel, ValidationError
from typing import Any
import re
import json 
import math
from decimal import Decimal

@dataclass
class AssertionResult:
    """Stores the result of evaluating a single assertion."""

    passed: bool
    message: str
    expected: Any
    actual: Any


class Assertion:
    """Base class for agent test assertions."""

    def evaluate(self, actual_output: Any) -> AssertionResult:
        raise NotImplementedError


class EqualsAssertion(Assertion):
    """Checks whether the actual output equals the expected output."""

    def __init__(self, expected: Any):
        self.expected = expected

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = actual_output == self.expected

        return AssertionResult(
            passed=passed,
            message=(
                f"Expected output to equal {self.expected!r}"
                if not passed
                else "Output matches expected value"
            ),
            expected=self.expected,
            actual=actual_output,
        )


class ContainsAssertion(Assertion):
    """Checks whether the expected value exists in the actual output."""

    def __init__(self, expected: str):
        self.expected = expected

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = (
            isinstance(actual_output, str)
            and self.expected in actual_output
        )

        return AssertionResult(
            passed=passed,
            message=(
                f"Expected output to contain {self.expected!r}"
                if not passed
                else f"Output contains {self.expected!r}"
            ),
            expected=self.expected,
            actual=actual_output,
        )


class NotContainsAssertion(Assertion):
    """Checks whether the expected value is absent from the actual output."""

    def __init__(self, expected: str):
        self.expected = expected

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = (
            isinstance(actual_output, str)
            and self.expected not in actual_output
        )

        return AssertionResult(
            passed=passed,
            message=(
                f"Expected output not to contain {self.expected!r}"
                if not passed
                else f"Output does not contain {self.expected!r}"
            ),
            expected=self.expected,
            actual=actual_output,
        )

class RegexAssertion(Assertion):
    """Checks whether the agent output matches a regex pattern."""

    def __init__(self, pattern: str):
        self.pattern = pattern
        self.regex = re.compile(pattern)

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = (
            isinstance(actual_output, str)
            and self.regex.search(actual_output) is not None
        )

        return AssertionResult(
            passed=passed,
            message=(
                f"Output matches pattern {self.pattern!r}"
                if passed
                else f"Expected output to match pattern {self.pattern!r}"
            ),
            expected=self.pattern,
            actual=actual_output,
        )
    
class JSONAssertion(Assertion):
    """Checks whether the agent output is valid JSON."""

    def evaluate(self, actual_output: Any) -> AssertionResult:
        try:
            if not isinstance(actual_output, str):
                raise TypeError("Output must be a string.")

            json.loads(actual_output)
            passed = True

        except (json.JSONDecodeError, TypeError):
            passed = False

        return AssertionResult(
            passed=passed,
            message=(
                "Output is valid JSON"
                if passed
                else "Output is not valid JSON"
            ),
            expected="Valid JSON",
            actual=actual_output,
        )

class PydanticModelAssertion(Assertion):
    """Validates JSON output against a Pydantic model."""

    def __init__(self, model: type[BaseModel]):
        self.model = model

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = False

        if isinstance(actual_output, str):
            try:
                self.model.model_validate_json(actual_output)
                passed = True
            except ValidationError:
                passed = False

        return AssertionResult(
            passed=passed,
            message=(
                f"Output matches {self.model.__name__}"
                if passed
                else f"Output does not match {self.model.__name__}"
            ),
            expected=self.model.__name__,
            actual=actual_output,
        )

class NumericAssertion(Assertion):
    """Checks whether a numeric output falls within a range."""

    def __init__(
        self,
        minimum: float | None = None,
        maximum: float | None = None,
    ):
        if minimum is None and maximum is None:
            raise ValueError("At least one of minimum or maximum is required.")

        if minimum is not None and maximum is not None:
            if minimum > maximum:
                raise ValueError("minimum cannot be greater than maximum.")

        self.minimum = minimum
        self.maximum = maximum

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = (
            isinstance(actual_output, (int, float))
            and not isinstance(actual_output, bool)
        )

        if passed and self.minimum is not None:
            passed = actual_output >= self.minimum

        if passed and self.maximum is not None:
            passed = actual_output <= self.maximum

        return AssertionResult(
            passed=passed,
            message=(
                "Output is within the expected numeric range"
                if passed
                else "Output is outside the expected numeric range or is not numeric"
            ),
            expected={
                "minimum": self.minimum,
                "maximum": self.maximum,
            },
            actual=actual_output,
        )

class ApproximateAssertion(Assertion):
    """Checks whether a numeric output is approximately equal to a value."""

    def __init__(self, expected: float, tolerance: float = 0.01):
        if tolerance < 0:
            raise ValueError("tolerance cannot be negative.")

        self.expected = expected
        self.tolerance = tolerance

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = False

        if (
            isinstance(actual_output, (int, float))
            and not isinstance(actual_output, bool)
        ):
            difference = abs(
                Decimal(str(actual_output)) - Decimal(str(self.expected))
            )

            passed = difference <= Decimal(str(self.tolerance))

        return AssertionResult(
            passed=passed,
            message=(
                f"Output is approximately equal to {self.expected}"
                if passed
                else f"Expected approximately {self.expected}, "
                     f"but received {actual_output}"
            ),
            expected=self.expected,
            actual=actual_output,
        )