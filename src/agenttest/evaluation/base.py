
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class EvaluationResult:
    """Stores the result of an agent evaluation."""

    evaluator_name: str
    score: float
    passed: bool
    reason: str
    details: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not 0.0 <= self.score <= 1.0:
            raise ValueError("Score must be between 0.0 and 1.0.")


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
