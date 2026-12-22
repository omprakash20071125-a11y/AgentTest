
import asyncio

import pytest

from agenttest.evaluation import (
    EvaluationResult,
    EvaluationSuite,
    ExactMatchEvaluator,
    KeywordCoverageEvaluator,
    LengthEvaluator,
    NumericEvaluator,
    EvaluationSuiteResult,
)
from agenttest.evaluation.llm_judge import LLMJudgeEvaluator


def test_evaluation_suite_runs_all_evaluators():
    suite = EvaluationSuite(
        evaluators=[
            KeywordCoverageEvaluator(["database", "index"]),
            LengthEvaluator(min_length=5),
        ]
    )

    result = suite.evaluate("A database index improves retrieval.")

    assert result.total == 2
    assert result.passed == 2
    assert result.failed == 0


def test_evaluation_suite_calculates_average_score():
    suite = EvaluationSuite(
        evaluators=[
            ExactMatchEvaluator("hello"),
            KeywordCoverageEvaluator(["hello", "world"]),
        ]
    )

    result = suite.evaluate("hello")

    assert result.average_score == 0.75


def test_evaluation_suite_calculates_pass_rate():
    suite = EvaluationSuite(
        evaluators=[
            ExactMatchEvaluator("hello"),
            LengthEvaluator(min_length=10),
        ]
    )

    result = suite.evaluate("hello")

    assert result.pass_rate == 0.5
    assert result.passed == 1
    assert result.failed == 1


def test_evaluation_suite_get_result():
    suite = EvaluationSuite(
        evaluators=[
            KeywordCoverageEvaluator(["database"]),
            LengthEvaluator(min_length=5),
        ]
    )

    result = suite.evaluate("database")

    keyword_result = result.get_result("keyword_coverage")

    assert keyword_result is not None
    assert keyword_result.passed is True


def test_evaluation_suite_returns_none_for_unknown_evaluator():
    suite = EvaluationSuite(
        evaluators=[LengthEvaluator(min_length=1)]
    )

    result = suite.evaluate("hello")

    assert result.get_result("unknown") is None


def test_evaluation_suite_rejects_empty_evaluators():
    with pytest.raises(ValueError):
        EvaluationSuite(evaluators=[])


def test_evaluation_suite_rejects_invalid_evaluators():
    with pytest.raises(TypeError):
        EvaluationSuite(evaluators=["invalid"])


def test_evaluation_suite_rejects_invalid_threshold():
    with pytest.raises(ValueError):
        EvaluationSuite(
            evaluators=[LengthEvaluator(min_length=1)],
            pass_threshold=1.5,
        )


def test_evaluation_suite_rejects_empty_name():
    with pytest.raises(ValueError):
        EvaluationSuite(
            evaluators=[LengthEvaluator(min_length=1)],
            name="",
        )


def test_evaluation_suite_result_empty_statistics():
    result = EvaluationSuiteResult(suite_name="empty")

    assert result.total == 0
    assert result.passed == 0
    assert result.failed == 0
    assert result.pass_rate == 0.0
    assert result.average_score == 0.0


def test_evaluation_suite_overall_passes_threshold():
    suite = EvaluationSuite(
        evaluators=[
            ExactMatchEvaluator("hello"),
            LengthEvaluator(min_length=1),
        ],
        pass_threshold=0.5,
    )

    result = suite.evaluate("hello")

    assert result.average_score == 1.0
    assert result.overall_passed is True


def test_evaluation_suite_overall_fails_threshold():
    suite = EvaluationSuite(
        evaluators=[
            ExactMatchEvaluator("hello"),
            LengthEvaluator(min_length=10),
        ],
        pass_threshold=0.75,
    )

    result = suite.evaluate("hello")

    assert result.average_score == 0.5
    assert result.overall_passed is False


def test_evaluation_suite_overall_passes_at_exact_threshold():
    suite = EvaluationSuite(
        evaluators=[
            ExactMatchEvaluator("hello"),
            LengthEvaluator(min_length=10),
        ],
        pass_threshold=0.5,
    )

    result = suite.evaluate("hello")

    assert result.overall_passed is True


def test_empty_evaluation_suite_result_does_not_pass():
    result = EvaluationSuiteResult(
        suite_name="empty",
        pass_threshold=0.0,
    )

    assert result.overall_passed is False


@pytest.mark.asyncio
async def test_evaluation_suite_runs_async_judges():
    async def judge(prompt):
        await asyncio.sleep(0.01)
        return {
            "score": 0.9,
            "reason": "Good response.",
        }

    evaluators = [
        LLMJudgeEvaluator(
            judge=judge,
            criterion="Evaluate correctness.",
            evaluator_name="correctness",
        ),
        LLMJudgeEvaluator(
            judge=judge,
            criterion="Evaluate relevance.",
            evaluator_name="relevance",
        ),
    ]

    suite = EvaluationSuite(
        name="async_evaluation",
        evaluators=evaluators,
        pass_threshold=0.8,
    )

    result = await suite.aevaluate(
        output="Database indexes improve query performance."
    )

    assert result.total == 2
    assert result.average_score == 0.9
    assert result.overall_passed is True


@pytest.mark.asyncio
async def test_evaluation_suite_runs_sync_judges_async():
    def judge(prompt):
        return {
            "score": 0.85,
            "reason": "Good response.",
        }

    evaluator = LLMJudgeEvaluator(
        judge=judge,
        criterion="Evaluate correctness.",
    )

    suite = EvaluationSuite(
        name="mixed_evaluation",
        evaluators=[evaluator],
        pass_threshold=0.8,
    )

    result = await suite.aevaluate(
        output="Indexes improve retrieval."
    )

    assert result.total == 1
    assert result.overall_passed is True


@pytest.mark.asyncio
async def test_evaluation_suite_isolates_async_evaluator_failures():
    async def working_judge(prompt):
        return {
            "score": 0.9,
            "reason": "Good response.",
        }

    async def failing_judge(prompt):
        raise RuntimeError("Judge API unavailable")

    evaluators = [
        LLMJudgeEvaluator(
            judge=working_judge,
            criterion="Evaluate correctness.",
            evaluator_name="correctness",
        ),
        LLMJudgeEvaluator(
            judge=failing_judge,
            criterion="Evaluate relevance.",
            evaluator_name="relevance",
        ),
    ]

    suite = EvaluationSuite(
        name="failure_isolation",
        evaluators=evaluators,
        pass_threshold=0.8,
    )

    result = await suite.aevaluate(
        output="Database indexes improve query performance."
    )

    assert result.total == 2
    assert result.passed == 1
    assert result.failed == 1

    failed_result = result.get_result("relevance")

    assert failed_result is not None
    assert failed_result.passed is False
    assert failed_result.score == 0.0
    assert failed_result.details["error_type"] == "RuntimeError"


def test_evaluation_suite_isolates_sync_evaluator_failures():
    def working_judge(prompt):
        return {
            "score": 0.9,
            "reason": "Good response.",
        }

    def failing_judge(prompt):
        raise RuntimeError("Judge API unavailable")

    evaluators = [
        LLMJudgeEvaluator(
            judge=working_judge,
            criterion="Evaluate correctness.",
            evaluator_name="correctness",
        ),
        LLMJudgeEvaluator(
            judge=failing_judge,
            criterion="Evaluate relevance.",
            evaluator_name="relevance",
        ),
    ]

    suite = EvaluationSuite(
        name="sync_failure_isolation",
        evaluators=evaluators,
        pass_threshold=0.8,
    )

    result = suite.evaluate(
        output="Database indexes improve query performance."
    )

    assert result.total == 2
    assert result.passed == 1
    assert result.failed == 1

    failed_result = result.get_result("relevance")

    assert failed_result is not None
    assert failed_result.passed is False
    assert failed_result.score == 0.0
    assert failed_result.details["error_type"] == "RuntimeError"
