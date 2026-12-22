import pytest

from agenttest.evaluation.judges import (
    CorrectnessEvaluator,
    RelevanceEvaluator,
    CompletenessEvaluator,
    CoherenceEvaluator,
    GroundednessEvaluator,
)


def mock_judge(prompt):
    return {
        "score": 0.95,
        "reason": "The response satisfies the evaluation criterion.",
    }


@pytest.mark.parametrize(
    "evaluator_class, expected_name",
    [
        (CorrectnessEvaluator, "correctness"),
        (RelevanceEvaluator, "relevance"),
        (CompletenessEvaluator, "completeness"),
        (CoherenceEvaluator, "coherence"),
        (GroundednessEvaluator, "groundedness"),
    ],
)
def test_specialized_evaluator_creation(
    evaluator_class,
    expected_name,
):
    evaluator = evaluator_class(judge=mock_judge)

    assert evaluator.evaluator_name == expected_name
    assert evaluator.threshold == 0.8


@pytest.mark.parametrize(
    "evaluator_class",
    [
        CorrectnessEvaluator,
        RelevanceEvaluator,
        CompletenessEvaluator,
        CoherenceEvaluator,
        GroundednessEvaluator,
    ],
)
def test_specialized_evaluator_evaluates_output(evaluator_class):
    evaluator = evaluator_class(judge=mock_judge)

    result = evaluator.evaluate(
        output="Database indexes improve query performance.",
        expected="Indexes improve database query performance.",
        context="Database indexes can speed up queries.",
    )

    assert result.passed is True
    assert result.score == 0.95
    assert result.reason
    assert result.details["criterion"]


def test_specialized_evaluator_supports_custom_threshold():
    evaluator = CorrectnessEvaluator(
        judge=mock_judge,
        threshold=0.9,
    )

    assert evaluator.threshold == 0.9


def test_specialized_evaluator_rejects_invalid_threshold():
    with pytest.raises(ValueError):
        CorrectnessEvaluator(
            judge=mock_judge,
            threshold=1.5,
        )
