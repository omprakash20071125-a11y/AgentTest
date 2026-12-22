
import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class EvaluationResult:
    evaluator_name: str
    score: float
    passed: bool
    reason: str
    details: dict[str, Any] = field(default_factory=dict)
    score_range: tuple[float, float] | None = None

    def __post_init__(self):
        # Validate the original score.
        if isinstance(self.score, bool):
            raise TypeError("score must be a numeric value, not bool.")

        if not isinstance(self.score, (int, float)):
            raise TypeError("score must be numeric.")

        if not math.isfinite(self.score):
            raise ValueError("score must be finite.")

        if not -1.0 <= self.score <= 1.0:
            raise ValueError("score must be between -1.0 and 1.0.")

        # Validate the optional score range.
        if self.score_range is not None:
            if (
                not isinstance(self.score_range, tuple)
                or len(self.score_range) != 2
            ):
                raise ValueError(
                    "score_range must be a tuple of two numbers."
                )

            lower, upper = self.score_range

            if (
                isinstance(lower, bool)
                or isinstance(upper, bool)
                or not isinstance(lower, (int, float))
                or not isinstance(upper, (int, float))
            ):
                raise ValueError("Invalid score_range.")

            if not math.isfinite(lower) or not math.isfinite(upper):
                raise ValueError("score_range values must be finite.")

            if lower >= upper:
                raise ValueError("Invalid score_range boundaries.")

            if not lower <= self.score <= upper:
                raise ValueError(
                    "score must fall within score_range."
                )

    @property
    def normalized_score(self) -> float:
        """Return the score normalized to the 0–1 range."""
        if self.score_range is None:
            return self.score

        lower, upper = self.score_range
        return (self.score - lower) / (upper - lower)


class Evaluator(ABC):
    """Base interface for all AgentTest evaluators."""

    @abstractmethod
    def evaluate(
        self,
        output: Any,
        expected: Any = None,
        context: Any = None,
    ) -> EvaluationResult:
        """Evaluate an agent's output."""
        raise NotImplementedError
