import math
from collections.abc import Callable

from agenttest.evaluation.base import Evaluator, EvaluationResult


class SemanticSimilarityEvaluator(Evaluator):
    """Evaluates semantic similarity using embedding vectors."""

    def __init__(
        self,
        expected: str,
        embedding_function: Callable[[str], list[float]],
        threshold: float = 0.8,
        score_range=(-1.0, 1.0),
    ):
        if not isinstance(expected, str) or not expected.strip():
            raise ValueError("Expected text must be a non-empty string.")

        if not callable(embedding_function):
            raise TypeError("embedding_function must be callable.")

        if (
            isinstance(threshold, bool)
            or not isinstance(threshold, (int, float))
            or not math.isfinite(threshold)
            or not 0.0 <= threshold <= 1.0
        ):
            raise ValueError("Threshold must be between 0.0 and 1.0.")

        self.expected = expected
        self.embedding_function = embedding_function
        self.threshold = float(threshold)

    @staticmethod
    def _validate_vector(vector: list[float]) -> list[float]:
        if not isinstance(vector, (list, tuple)) or not vector:
            raise ValueError("Embedding must be a non-empty list or tuple.")

        validated = []

        for value in vector:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("Embedding values must be numeric.")

            if not math.isfinite(value):
                raise ValueError("Embedding values must be finite.")

            validated.append(float(value))

        if all(value == 0.0 for value in validated):
            raise ValueError("Embedding cannot be a zero vector.")

        return validated

    @staticmethod
    def _cosine_similarity(
        vector_a: list[float],
        vector_b: list[float],
    ) -> float:
        if len(vector_a) != len(vector_b):
            raise ValueError("Embedding dimensions must match.")

        dot_product = sum(
            a * b for a, b in zip(vector_a, vector_b)
        )

        norm_a = math.sqrt(sum(a * a for a in vector_a))
        norm_b = math.sqrt(sum(b * b for b in vector_b))

        return dot_product / (norm_a * norm_b)

    def evaluate(self, output, expected=None, context=None):
        if not isinstance(output, str) or not output.strip():
            raise ValueError("Output must be a non-empty string.")

        expected_vector = self._validate_vector(
            self.embedding_function(self.expected)
        )

        actual_vector = self._validate_vector(
            self.embedding_function(output)
        )

        similarity = self._cosine_similarity(
            expected_vector,
            actual_vector,
        )

        passed = similarity >= self.threshold

        return EvaluationResult(
            evaluator_name="semantic_similarity",
            score=similarity,
            passed=passed,
            reason=(
                f"Semantic similarity {similarity:.4f} "
                f"{'meets' if passed else 'does not meet'} "
                f"the threshold {self.threshold:.4f}."
            ),
            details={
                "similarity": similarity,
                "threshold": self.threshold,
            },
        )
