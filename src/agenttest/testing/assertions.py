from dataclasses import dataclass
from pydantic import BaseModel, ValidationError
from typing import Any
import re
import json 
import math
from decimal import Decimal
from collections.abc import Callable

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


class AllOfAssertion(Assertion):
    """Passes only when all provided assertions pass."""

    def __init__(self, assertions: list[Assertion]):
        if not isinstance(assertions, list) or not assertions:
            raise ValueError("assertions must be a non-empty list.")

        if not all(isinstance(assertion, Assertion) for assertion in assertions):
            raise TypeError("Every item must be an Assertion instance.")

        self.assertions = list(assertions)

    def evaluate(self, actual_output: Any) -> AssertionResult:
        results = [
            assertion.evaluate(actual_output)
            for assertion in self.assertions
        ]

        passed_count = sum(result.passed for result in results)
        total_count = len(results)
        passed = passed_count == total_count

        failed_messages = [
            result.message for result in results if not result.passed
        ]

        message = (
            f"All {total_count} assertions passed."
            if passed
            else (
                f"{passed_count} of {total_count} assertions passed. "
                f"Failures: {'; '.join(failed_messages)}"
            )
        )

        return AssertionResult(
            passed=passed,
            message=message,
            expected=[result.expected for result in results],
            actual=actual_output,
        )


class AnyOfAssertion(Assertion):
    """Passes when at least one provided assertion passes."""

    def __init__(self, assertions: list[Assertion]):
        if not isinstance(assertions, list) or not assertions:
            raise ValueError("assertions must be a non-empty list.")

        if not all(isinstance(assertion, Assertion) for assertion in assertions):
            raise TypeError("Every item must be an Assertion instance.")

        self.assertions = list(assertions)

    def evaluate(self, actual_output: Any) -> AssertionResult:
        results = [
            assertion.evaluate(actual_output)
            for assertion in self.assertions
        ]

        passed_count = sum(result.passed for result in results)
        total_count = len(results)
        passed = passed_count > 0

        message = (
            f"At least one assertion passed ({passed_count}/{total_count})."
            if passed
            else f"All {total_count} assertions failed."
        )

        return AssertionResult(
            passed=passed,
            message=message,
            expected=[result.expected for result in results],
            actual=actual_output,
        )


class NotAssertion(Assertion):
    """Passes when the wrapped assertion fails."""

    def __init__(self, assertion: Assertion):
        if not isinstance(assertion, Assertion):
            raise TypeError("assertion must be an Assertion instance.")

        self.assertion = assertion

    def evaluate(self, actual_output: Any) -> AssertionResult:
        result = self.assertion.evaluate(actual_output)
        passed = not result.passed

        return AssertionResult(
            passed=passed,
            message=(
                f"Negated assertion passed: {result.message}"
                if passed
                else f"Negated assertion failed: {result.message}"
            ),
            expected=f"NOT ({result.expected})",
            actual=result.actual,
        )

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

class JSONPathAssertion(Assertion):
    """Checks whether a value at a JSON path matches the expected value."""

    def __init__(self, path: str, expected: Any):
        if not isinstance(path, str) or not path.startswith("$"):
            raise ValueError("JSON path must start with '$'.")

        self.path = path
        self.expected = expected

        # Parse the path into object keys and array indexes.
        self.tokens = []
        position = 1

        while position < len(path):
            match = re.match(
                r"\.([a-zA-Z_][a-zA-Z0-9_]*)|\[(\d+)\]",
                path[position:],
            )

            if not match:
                raise ValueError(f"Invalid JSON path: {path}")

            key, index = match.groups()

            if key is not None:
                self.tokens.append(key)
            else:
                self.tokens.append(int(index))

            position += match.end()

    def evaluate(self, actual_output: Any) -> AssertionResult:
        try:
            if not isinstance(actual_output, str):
                raise TypeError("Output must be a JSON string.")

            data = json.loads(actual_output)

        except (json.JSONDecodeError, TypeError):
            return AssertionResult(
                passed=False,
                message="Output is not valid JSON",
                expected=self.expected,
                actual=actual_output,
            )

        current = data

        for token in self.tokens:
            try:
                if isinstance(token, str) and isinstance(current, dict):
                    current = current[token]
                elif isinstance(token, int) and isinstance(current, list):
                    current = current[token]
                else:
                    raise KeyError(token)

            except (KeyError, IndexError):
                return AssertionResult(
                    passed=False,
                    message=f"JSON path '{self.path}' was not found",
                    expected=self.expected,
                    actual=None,
                )

        passed = current == self.expected

        return AssertionResult(
            passed=passed,
            message=(
                f"Value at '{self.path}' matches expected value"
                if passed
                else f"Value at '{self.path}' does not match expected value"
            ),
            expected=self.expected,
            actual=current,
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

class TypeAssertion(Assertion):
    """Checks whether the output has the expected Python type."""

    def __init__(self, expected_type: type):
        self.expected_type = expected_type

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = isinstance(actual_output, self.expected_type)

        return AssertionResult(
            passed=passed,
            message=(
                f"Output has the expected type "
                f"{self.expected_type.__name__}"
                if passed
                else f"Expected type {self.expected_type.__name__}, "
                     f"but received {type(actual_output).__name__}"
            ),
            expected=self.expected_type.__name__,
            actual=type(actual_output).__name__,
        )

class LengthAssertion(Assertion):
    """Checks whether the output has the expected length."""

    def __init__(self, expected_length: int):
        if (
            isinstance(expected_length, bool)
            or not isinstance(expected_length, int)
        ):
            raise TypeError("expected_length must be an integer.")

        if expected_length < 0:
            raise ValueError("expected_length cannot be negative.")

        self.expected_length = expected_length

    def evaluate(self, actual_output: Any) -> AssertionResult:
        try:
            actual_length = len(actual_output)
            passed = actual_length == self.expected_length
        except TypeError:
            actual_length = None
            passed = False

        return AssertionResult(
            passed=passed,
            message=(
                f"Output has the expected length {self.expected_length}"
                if passed
                else f"Expected length {self.expected_length}, "
                     f"but received {actual_length}"
            ),
            expected=self.expected_length,
            actual=actual_length,
        )

class EmptyAssertion(Assertion):
    """Checks whether the agent output is empty."""

    def evaluate(self, actual_output: Any) -> AssertionResult:
        try:
            passed = len(actual_output) == 0
        except TypeError:
            passed = False

        return AssertionResult(
            passed=passed,
            message=(
                "Output is empty"
                if passed
                else "Expected an empty output, "
                     f"but received {actual_output}"
            ),
            expected="empty",
            actual=actual_output,
        )

class NotEmptyAssertion(Assertion):
    """Checks whether the agent output is not empty."""

    def evaluate(self, actual_output: Any) -> AssertionResult:
        try:
            passed = len(actual_output) > 0
        except TypeError:
            passed = False

        return AssertionResult(
            passed=passed,
            message=(
                "Output is not empty"
                if passed
                else "Expected a non-empty output, "
                     f"but received {actual_output}"
            ),
            expected="non-empty",
            actual=actual_output,
        )

class GreaterThanAssertion(Assertion):
    """Checks whether the output is greater than the expected value."""

    def __init__(self, expected: float):
        if isinstance(expected, bool) or not isinstance(expected, (int, float)):
            raise TypeError("expected must be a number.")

        self.expected = expected

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = (
            isinstance(actual_output, (int, float))
            and not isinstance(actual_output, bool)
            and actual_output > self.expected
        )

        return AssertionResult(
            passed=passed,
            message=(
                f"Output is greater than {self.expected}"
                if passed
                else f"Expected a value greater than {self.expected}, "
                     f"but received {actual_output}"
            ),
            expected=f"> {self.expected}",
            actual=actual_output,
        )

class LessThanAssertion(Assertion):
    """Checks whether the output is less than the expected value."""

    def __init__(self, expected: float):
        if isinstance(expected, bool) or not isinstance(expected, (int, float)):
            raise TypeError("expected must be a number.")

        self.expected = expected

    def evaluate(self, actual_output: Any) -> AssertionResult:
        passed = (
            isinstance(actual_output, (int, float))
            and not isinstance(actual_output, bool)
            and actual_output < self.expected
        )

        return AssertionResult(
            passed=passed,
            message=(
                f"Output is less than {self.expected}"
                if passed
                else f"Expected a value less than {self.expected}, "
                     f"but received {actual_output}"
            ),
            expected=f"< {self.expected}",
            actual=actual_output,
        )

class CustomAssertion(Assertion):
    """Allows users to define custom validation logic."""

    def __init__(
        self,
        check: Callable[[Any], bool],
        description: str = "Custom assertion",
    ):
        if not callable(check):
            raise TypeError("check must be callable.")

        self.check = check
        self.description = description

    def evaluate(self, actual_output: Any) -> AssertionResult:
        try:
            passed = bool(self.check(actual_output))
            message = (
                f"{self.description} passed"
                if passed
                else f"{self.description} failed"
            )

        except Exception as error:
            passed = False
            message = (
                f"{self.description} raised an exception: "
                f"{type(error).__name__}: {error}"
            )

        return AssertionResult(
            passed=passed,
            message=message,
            expected=self.description,
            actual=actual_output,
        )