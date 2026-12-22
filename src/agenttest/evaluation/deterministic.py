import math
from numbers import Real

from agenttest.evaluation.base import EvaluationResult, Evaluator


class KeywordCoverageEvaluator(Evaluator):
    """Evaluates how many expected keywords appear in an output."""

    def __init__(
        self,
        keywords: list[str],
        threshold: float = 0.8,
    ):
        if not keywords:
            raise ValueError("At least one keyword is required.")

        if not 0.0 <= threshold <= 1.0:
            raise ValueError("Threshold must be between 0.0 and 1.0.")

        if any(not isinstance(word, str) or not word.strip() for word in keywords):
            raise ValueError("All keywords must be non-empty strings.")

        self.keywords = list(dict.fromkeys(
            word.strip().casefold() for word in keywords
        ))
        self.threshold = threshold

    def evaluate(
        self,
        output: str,
        expected=None,
        context=None,
    ) -> EvaluationResult:

        if not isinstance(output, str):
            raise TypeError("Output must be a string.")

        normalized_output = output.casefold()

        matched = [
            word for word in self.keywords
            if word in normalized_output
        ]

        missing = [
            word for word in self.keywords
            if word not in normalized_output
        ]

        score = len(matched) / len(self.keywords)
        passed = score >= self.threshold

        return EvaluationResult(
            evaluator_name="keyword_coverage",
            score=score,
            passed=passed,
            reason=(
                f"The response contains {len(matched)} "
                f"out of {len(self.keywords)} expected keywords."
            ),
            details={
                "matched_keywords": matched,
                "missing_keywords": missing,
                "total_keywords": len(self.keywords),
            },
        )

class ExactMatchEvaluator(Evaluator):
    """Checks whether output exactly matches the expected value."""

    def __init__(self, expected):
        self.expected = expected

    def evaluate(self, output, expected=None, context=None):
        passed = output == self.expected

        return EvaluationResult(
            evaluator_name="exact_match",
            score=1.0 if passed else 0.0,
            passed=passed,
            reason=(
                "Output exactly matches the expected value."
                if passed
                else "Output does not match the expected value."
            ),
            details={
                "expected": self.expected,
                "actual": output,
            },
        )


class NumericEvaluator(Evaluator):
    """Evaluates numerical output against an expected value."""

    def __init__(self, expected: Real, tolerance: float = 0.0):
        if isinstance(expected, bool) or not isinstance(expected, Real):
            raise TypeError("Expected value must be numeric.")

        if not math.isfinite(expected):
            raise ValueError("Expected value must be finite.")

        if isinstance(tolerance, bool) or not isinstance(tolerance, Real):
            raise TypeError("Tolerance must be numeric.")

        if not math.isfinite(tolerance) or tolerance < 0:
            raise ValueError("Tolerance must be finite and non-negative.")

        self.expected = expected
        self.tolerance = tolerance

    def evaluate(self, output, expected=None, context=None):
        if isinstance(output, bool) or not isinstance(output, Real):
            raise TypeError("Output must be numeric.")

        if not math.isfinite(output):
            raise ValueError("Output must be finite.")

        error = abs(output - self.expected)
        passed = error <= self.tolerance

        return EvaluationResult(
            evaluator_name="numeric",
            score=1.0 if passed else 0.0,
            passed=passed,
            reason=(
                f"Numerical error {error} is within tolerance "
                f"{self.tolerance}."
                if passed
                else f"Numerical error {error} exceeds tolerance "
                f"{self.tolerance}."
            ),
            details={
                "expected": self.expected,
                "actual": output,
                "absolute_error": error,
                "tolerance": self.tolerance,
            },
        )


class LengthEvaluator(Evaluator):
    """Checks whether output length satisfies configured constraints."""

    def __init__(
        self,
        min_length: int | None = None,
        max_length: int | None = None,
        unit: str = "characters",
    ):
        if min_length is None and max_length is None:
            raise ValueError("At least one length constraint is required.")

        for name, value in (
            ("min_length", min_length),
            ("max_length", max_length),
        ):
            if value is not None and (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value < 0
            ):
                raise ValueError(f"{name} must be a non-negative integer.")

        if (
            min_length is not None
            and max_length is not None
            and min_length > max_length
        ):
            raise ValueError("min_length cannot exceed max_length.")

        if unit not in {"characters", "words"}:
            raise ValueError("unit must be 'characters' or 'words'.")

        self.min_length = min_length
        self.max_length = max_length
        self.unit = unit

    def evaluate(self, output, expected=None, context=None):
        if not isinstance(output, str):
            raise TypeError("Output must be a string.")

        actual_length = (
            len(output)
            if self.unit == "characters"
            else len(output.split())
        )

        passed = (
            (self.min_length is None or actual_length >= self.min_length)
            and
            (self.max_length is None or actual_length <= self.max_length)
        )

        return EvaluationResult(
            evaluator_name="length",
            score=1.0 if passed else 0.0,
            passed=passed,
            reason=(
                f"Output length of {actual_length} {self.unit} "
                "satisfies the configured constraints."
                if passed
                else f"Output length of {actual_length} {self.unit} "
                "violates the configured constraints."
            ),
            details={
                "actual_length": actual_length,
                "unit": self.unit,
                "min_length": self.min_length,
                "max_length": self.max_length,
            },
        )
