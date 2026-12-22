from dataclasses import dataclass, field
from typing import Any
import asyncio
import inspect
from agenttest.evaluation.base import Evaluator, EvaluationResult



@dataclass
class EvaluationSuiteResult:
    """Stores aggregated results from an evaluation suite."""

    suite_name: str
    results: list[EvaluationResult] = field(default_factory=list)
    pass_threshold: float = 1.0

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def passed(self) -> int:
        return sum(result.passed for result in self.results)

    @property
    def failed(self) -> int:
        return self.total - self.passed

    @property
    def pass_rate(self) -> float:
        if self.total == 0:
            return 0.0

        return self.passed / self.total

    @property
    def average_score(self) -> float:
        if self.total == 0:
            return 0.0

        return sum(result.score for result in self.results) / self.total

    @property
    def overall_passed(self) -> bool:
        return (
            self.total > 0
            and self.average_score >= self.pass_threshold
        )

    @property
    def successful_results(self) -> list[EvaluationResult]:
        return [result for result in self.results if result.passed]

    @property
    def failed_results(self) -> list[EvaluationResult]:
        return [result for result in self.results if not result.passed]

    def get_result(self, evaluator_name: str) -> EvaluationResult | None:
        for result in self.results:
            if result.evaluator_name == evaluator_name:
                return result

        return None



class EvaluationSuite:
    """Runs multiple evaluators against the same agent output."""

    def __init__(
        self,
        evaluators: list[Evaluator],
        name: str = "evaluation_suite",
        pass_threshold: float = 1.0,
    ):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Suite name must be a non-empty string.")

        if not isinstance(evaluators, list) or not evaluators:
            raise ValueError("At least one evaluator is required.")

        if any(not isinstance(item, Evaluator) for item in evaluators):
            raise TypeError("All items must be Evaluator instances.")

        if (
            isinstance(pass_threshold, bool)
            or not isinstance(pass_threshold, (int, float))
            or not 0.0 <= pass_threshold <= 1.0
        ):
            raise ValueError("pass_threshold must be between 0.0 and 1.0.")

        self.name = name
        self.evaluators = list(evaluators)
        self.pass_threshold = float(pass_threshold)

    def evaluate(
        self,
        output: Any,
        expected: Any = None,
        context: Any = None,
    ) -> EvaluationSuiteResult:
        results = []

        for evaluator in self.evaluators:
            result = evaluator.evaluate(
                output=output,
                expected=expected,
                context=context,
            )

            if not isinstance(result, EvaluationResult):
                raise TypeError(
                    f"{type(evaluator).__name__} must return "
                    "an EvaluationResult."
                )

            results.append(result)

        return EvaluationSuiteResult(
            suite_name=self.name,
            results=results,
            pass_threshold=self.pass_threshold,
        )


    async def aevaluate(
        self,
        output,
        expected=None,
        context=None,
    ):
        """Evaluate output using all evaluators concurrently."""

        async def run_evaluator(evaluator):
            if inspect.iscoroutinefunction(evaluator.evaluate):
                return await evaluator.evaluate(
                    output=output,
                    expected=expected,
                    context=context,
                )

            if hasattr(evaluator, "aevaluate"):
                return await evaluator.aevaluate(
                    output=output,
                    expected=expected,
                    context=context,
                )

            return await asyncio.to_thread(
                evaluator.evaluate,
                output=output,
                expected=expected,
                context=context,
            )

        results = await asyncio.gather(
            *(run_evaluator(evaluator) for evaluator in self.evaluators)
        )

        return EvaluationSuiteResult(
            suite_name=self.name,
            results=results,
            pass_threshold=self.pass_threshold,
        )
