
import pytest

from agenttest.evaluation import (
    EvaluationResult,
    KeywordCoverageEvaluator,
)
from agenttest.evaluation import (
    ExactMatchEvaluator,
    LengthEvaluator,
    NumericEvaluator,
)


def test_keyword_coverage_all_keywords_match():
    evaluator = KeywordCoverageEvaluator(
        keywords=["database", "index", "query"],
        threshold=0.8,
    )

    result = evaluator.evaluate(
        "A database index improves query performance."
    )

    assert result.score == 1.0
    assert result.passed is True
    assert result.details["matched_keywords"] == [
        "database", "index", "query"
    ]



def test_keyword_coverage_partial_match():
    evaluator = KeywordCoverageEvaluator(
        keywords=["database", "index", "query", "performance"],
        threshold=0.75,
    )

    result = evaluator.evaluate(
        "A database index improves retrieval."
    )

    assert result.score == 0.5
    assert result.passed is False
    assert result.details["missing_keywords"] == [
        "query", "performance"
    ]



def test_keyword_coverage_is_case_insensitive():
    evaluator = KeywordCoverageEvaluator(
        keywords=["DATABASE", "INDEX"],
    )

    result = evaluator.evaluate("database INDEX")

    assert result.score == 1.0


def test_keyword_coverage_rejects_empty_keywords():
    with pytest.raises(ValueError):
        KeywordCoverageEvaluator(keywords=[])


def test_keyword_coverage_rejects_invalid_threshold():
    with pytest.raises(ValueError):
        KeywordCoverageEvaluator(
            keywords=["database"],
            threshold=1.5,
        )


def test_keyword_coverage_rejects_non_string_output():
    evaluator = KeywordCoverageEvaluator(["database"])

    with pytest.raises(TypeError):
        evaluator.evaluate(123)


def test_evaluation_result_rejects_invalid_score():
    with pytest.raises(ValueError):
        EvaluationResult(
            evaluator_name="test",
            score=1.5,
            passed=True,
            reason="Invalid score",
        )


# Exact match tests

def test_exact_match_passes():
    evaluator = ExactMatchEvaluator(expected="Hello world")

    result = evaluator.evaluate("Hello world")

    assert result.passed is True
    assert result.score == 1.0


def test_exact_match_fails():
    evaluator = ExactMatchEvaluator(expected="Hello world")

    result = evaluator.evaluate("Hello there")

    assert result.passed is False
    assert result.score == 0.0


def test_exact_match_supports_dict_output():
    expected = {"answer": 42}
    evaluator = ExactMatchEvaluator(expected=expected)

    result = evaluator.evaluate({"answer": 42})

    assert result.passed is True


# Numeric evaluator tests

def test_numeric_evaluator_passes_within_tolerance():
    evaluator = NumericEvaluator(expected=100, tolerance=2)

    result = evaluator.evaluate(101)

    assert result.passed is True
    assert result.details["absolute_error"] == 1


def test_numeric_evaluator_fails_outside_tolerance():
    evaluator = NumericEvaluator(expected=100, tolerance=2)

    result = evaluator.evaluate(105)

    assert result.passed is False
    assert result.details["absolute_error"] == 5


def test_numeric_evaluator_passes_exact_match():
    evaluator = NumericEvaluator(expected=42)

    result = evaluator.evaluate(42)

    assert result.passed is True


def test_numeric_evaluator_rejects_non_numeric_output():
    evaluator = NumericEvaluator(expected=42)

    with pytest.raises(TypeError):
        evaluator.evaluate("42")


def test_numeric_evaluator_rejects_negative_tolerance():
    with pytest.raises(ValueError):
        NumericEvaluator(expected=42, tolerance=-1)


def test_numeric_evaluator_rejects_boolean_output():
    evaluator = NumericEvaluator(expected=1)

    with pytest.raises(TypeError):
        evaluator.evaluate(True)


# Length evaluator tests

def test_length_evaluator_passes_character_constraints():
    evaluator = LengthEvaluator(
        min_length=5,
        max_length=20,
    )

    result = evaluator.evaluate("Hello world")

    assert result.passed is True
    assert result.details["actual_length"] == 11


def test_length_evaluator_fails_minimum_constraint():
    evaluator = LengthEvaluator(min_length=10)

    result = evaluator.evaluate("Hello")

    assert result.passed is False


def test_length_evaluator_fails_maximum_constraint():
    evaluator = LengthEvaluator(max_length=5)

    result = evaluator.evaluate("Hello world")

    assert result.passed is False


def test_length_evaluator_counts_words():
    evaluator = LengthEvaluator(
        min_length=3,
        max_length=5,
        unit="words",
    )

    result = evaluator.evaluate("AgentTest evaluates AI agents")

    assert result.passed is True
    assert result.details["actual_length"] == 4


def test_length_evaluator_rejects_invalid_unit():
    with pytest.raises(ValueError):
        LengthEvaluator(min_length=1, unit="sentences")


def test_length_evaluator_requires_constraint():
    with pytest.raises(ValueError):
        LengthEvaluator()

def test_evaluation_result_accepts_negative_score():
    result = EvaluationResult(
        evaluator_name="semantic_similarity",
        score=-1.0,
        passed=False,
        reason="Opposite vectors",
    )

    assert result.score == -1.0


def test_evaluation_result_rejects_non_finite_score():
    with pytest.raises(ValueError):
        EvaluationResult(
            evaluator_name="test",
            score=float("nan"),
            passed=False,
            reason="Invalid score",
        )


def test_evaluation_result_accepts_negative_score():
    result = EvaluationResult(
        evaluator_name="semantic_similarity",
        score=-1.0,
        passed=False,
        reason="Opposite vectors",
    )

    assert result.score == -1.0


def test_evaluation_result_rejects_non_finite_score():
    with pytest.raises(ValueError):
        EvaluationResult(
            evaluator_name="test",
            score=float("nan"),
            passed=False,
            reason="Invalid score",
        )


def test_evaluation_result_rejects_score_above_one():
    with pytest.raises(ValueError):
        EvaluationResult(
            evaluator_name="test",
            score=1.1,
            passed=False,
            reason="Invalid score",
        )


def test_evaluation_result_rejects_boolean_score():
    with pytest.raises(TypeError):
        EvaluationResult(
            evaluator_name="test",
            score=True,
            passed=False,
            reason="Invalid score",
        )
