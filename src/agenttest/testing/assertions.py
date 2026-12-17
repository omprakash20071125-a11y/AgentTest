
from dataclasses import dataclass
from typing import Any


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
