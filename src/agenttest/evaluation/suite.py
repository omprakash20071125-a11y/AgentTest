import asyncio
import inspect
from dataclasses import dataclass, field

from agenttest.evaluation.base import EvaluationResult, Evaluator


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
        if not self.results:
            return 0.0

        return sum(
            result.normalized_score
            for result in self.results
        ) / len(self.results)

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
        output,
        expected=None,
        context=None,
    ):
        """Evaluate output using all evaluators with failure isolation."""

        results = []

        for evaluator in self.evaluators:
            evaluator_name = getattr(
                evaluator,
                "evaluator_name",
                evaluator.__class__.__name__,
            )

            try:
                result = evaluator.evaluate(
                    output=output,
                    expected=expected,
                    context=context,
                )

                results.append(result)

            except Exception as exc:  # noqa: BLE001
                results.append(
                    EvaluationResult(
                        evaluator_name=evaluator_name,
                        score=0.0,
                        passed=False,
                        reason=f"Evaluator failed: {exc}",
                        details={
                            "error_type": type(exc).__name__,
                            "error": str(exc),
                        },
                    )
                )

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
        """Evaluate output concurrently with failure isolation."""

        async def run_evaluator(evaluator):
            evaluator_name = getattr(
                evaluator,
                "evaluator_name",
                evaluator.__class__.__name__,
            )

            try:
                async_method = getattr(
                    evaluator,
                    "aevaluate",
                    None,
                )

                if callable(async_method):
                    result = await async_method(
                        output=output,
                        expected=expected,
                        context=context,
                    )

                elif inspect.iscoroutinefunction(evaluator.evaluate):
                    result = await evaluator.evaluate(
                        output=output,
                        expected=expected,
                        context=context,
                    )

                else:
                    result = await asyncio.to_thread(
                        evaluator.evaluate,
                        output=output,
                        expected=expected,
                        context=context,
                    )

                return result

            except Exception as exc:  # noqa: BLE001
                return EvaluationResult(
                    evaluator_name=evaluator_name,
                    score=0.0,
                    passed=False,
                    reason=f"Evaluator failed: {exc}",
                    details={
                        "error_type": type(exc).__name__,
                        "error": str(exc),
                    },
                )

        results = await asyncio.gather(
            *[
                run_evaluator(evaluator)
                for evaluator in self.evaluators
            ]
        )

        return EvaluationSuiteResult(
            suite_name=self.name,
            results=results,
            pass_threshold=self.pass_threshold,
        )
