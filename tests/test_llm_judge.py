import pytest

from agenttest.evaluation.llm_judge import LLMJudgeEvaluator


def fake_judge(prompt):
    return {
        "score": 0.9,
        "reason": "The response is accurate and relevant.",
    }


def test_llm_judge_passes():
    evaluator = LLMJudgeEvaluator(
        judge=fake_judge,
        criterion="Evaluate correctness.",
        threshold=0.7,
    )

    result = evaluator.evaluate(
        output="Indexes improve database retrieval.",
        expected="Indexes improve query performance.",
    )

    assert result.passed is True
    assert result.score == 0.9
    assert result.evaluator_name == "llm_judge"


def test_llm_judge_fails_below_threshold():
    def judge(prompt):
        return {
            "score": 0.4,
            "reason": "The response is incomplete.",
        }

    evaluator = LLMJudgeEvaluator(
        judge=judge,
        criterion="Evaluate completeness.",
        threshold=0.7,
    )

    result = evaluator.evaluate("Incomplete answer")

    assert result.passed is False
    assert result.score == 0.4


def test_llm_judge_rejects_non_dictionary_response():
    evaluator = LLMJudgeEvaluator(
        judge=lambda prompt: "invalid",
        criterion="Evaluate correctness.",
    )

    with pytest.raises(TypeError):
        evaluator.evaluate("Some answer")


@pytest.mark.parametrize("score", [True, float("nan"), float("inf"), -0.1, 1.1])
def test_llm_judge_rejects_invalid_score(score):
    evaluator = LLMJudgeEvaluator(
        judge=lambda prompt: {
            "score": score,
            "reason": "Test",
        },
        criterion="Evaluate correctness.",
    )

    with pytest.raises(ValueError):
        evaluator.evaluate("Some answer")


def test_llm_judge_rejects_missing_reason():
    evaluator = LLMJudgeEvaluator(
        judge=lambda prompt: {"score": 0.9},
        criterion="Evaluate correctness.",
    )

    with pytest.raises(ValueError):
        evaluator.evaluate("Some answer")


def test_llm_judge_passes_expected_and_context_to_prompt():
    captured = {}

    def judge(prompt):
        captured["prompt"] = prompt
        return {
            "score": 0.9,
            "reason": "Good response.",
        }

    evaluator = LLMJudgeEvaluator(
        judge=judge,
        criterion="Evaluate relevance.",
    )

    evaluator.evaluate(
        output="An index speeds up database queries.",
        expected="Explain database indexing.",
        context="Database fundamentals.",
    )

    assert "database indexing" in captured["prompt"]
    assert "Database fundamentals" in captured["prompt"]
    assert "An index speeds up database queries" in captured["prompt"]
