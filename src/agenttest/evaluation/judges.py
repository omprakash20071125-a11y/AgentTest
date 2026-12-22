from collections.abc import Callable
from typing import Any

from agenttest.evaluation.llm_judge import LLMJudgeEvaluator


class CorrectnessEvaluator(LLMJudgeEvaluator):
    """Evaluates the factual correctness of an agent response."""

    def __init__(
        self,
        judge: Callable[[str], Any],
        threshold: float = 0.8,
    ):
        super().__init__(
            judge=judge,
            criterion=(
                "Evaluate whether the response is factually correct. "
                "Check for inaccurate statements, incorrect reasoning, "
                "and factual contradictions."
            ),
            threshold=threshold,
            evaluator_name="correctness",
        )


class RelevanceEvaluator(LLMJudgeEvaluator):
    """Evaluates how relevant a response is to the user's request."""

    def __init__(
        self,
        judge: Callable[[str], Any],
        threshold: float = 0.8,
    ):
        super().__init__(
            judge=judge,
            criterion=(
                "Evaluate whether the response directly addresses the "
                "user's request. Penalize irrelevant information, "
                "unnecessary digressions, and missed intent."
            ),
            threshold=threshold,
            evaluator_name="relevance",
        )


class CompletenessEvaluator(LLMJudgeEvaluator):
    """Evaluates whether a response covers all required information."""

    def __init__(
        self,
        judge: Callable[[str], Any],
        threshold: float = 0.8,
    ):
        super().__init__(
            judge=judge,
            criterion=(
                "Evaluate whether the response covers all important "
                "requirements and aspects of the request. Identify "
                "missing information and incomplete explanations."
            ),
            threshold=threshold,
            evaluator_name="completeness",
        )


class CoherenceEvaluator(LLMJudgeEvaluator):
    """Evaluates the logical consistency and clarity of a response."""

    def __init__(
        self,
        judge: Callable[[str], Any],
        threshold: float = 0.8,
    ):
        super().__init__(
            judge=judge,
            criterion=(
                "Evaluate whether the response is logically structured, "
                "clear, consistent, and easy to understand. Identify "
                "contradictions and confusing reasoning."
            ),
            threshold=threshold,
            evaluator_name="coherence",
        )


class GroundednessEvaluator(LLMJudgeEvaluator):
    """Evaluates whether a response is supported by supplied context."""

    def __init__(
        self,
        judge: Callable[[str], Any],
        threshold: float = 0.8,
    ):
        super().__init__(
            judge=judge,
            criterion=(
                "Evaluate whether the response's factual claims are "
                "supported by the provided context. Penalize unsupported "
                "claims, fabricated details, and misleading statements."
            ),
            threshold=threshold,
            evaluator_name="groundedness",
        )
