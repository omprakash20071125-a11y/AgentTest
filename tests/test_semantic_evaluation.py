
import pytest

from agenttest.evaluation import SemanticSimilarityEvaluator


def fake_embedding(text):
    """Deterministic fake embedding for testing."""

    embeddings = {
        "database index": [1.0, 0.0],
        "indexes improve database searches": [0.9, 0.1],
        "unrelated topic": [0.0, 1.0],
        "opposite direction": [-1.0, 0.0],
    }

    return embeddings[text]


def test_semantic_similarity_passes():
    evaluator = SemanticSimilarityEvaluator(
        expected="database index",
        embedding_function=fake_embedding,
        threshold=0.8,
    )

    result = evaluator.evaluate(
        "indexes improve database searches"
    )

    assert result.passed is True
    assert result.score > 0.9


def test_semantic_similarity_fails():
    evaluator = SemanticSimilarityEvaluator(
        expected="database index",
        embedding_function=fake_embedding,
        threshold=0.8,
    )

    result = evaluator.evaluate("unrelated topic")

    assert result.passed is False
    assert result.score == 0.0


def test_semantic_similarity_handles_opposite_vectors():
    evaluator = SemanticSimilarityEvaluator(
        expected="database index",
        embedding_function=fake_embedding,
        threshold=0.0,
    )

    result = evaluator.evaluate("opposite direction")

    assert result.score == -1.0
    assert result.passed is False


def test_semantic_similarity_rejects_dimension_mismatch():
    def bad_embedding(text):
        if text == "expected":
            return [1.0, 0.0]
        return [1.0, 0.0, 0.0]

    evaluator = SemanticSimilarityEvaluator(
        expected="expected",
        embedding_function=bad_embedding,
    )

    with pytest.raises(ValueError):
        evaluator.evaluate("actual")


def test_semantic_similarity_rejects_empty_output():
    evaluator = SemanticSimilarityEvaluator(
        expected="database",
        embedding_function=lambda text: [1.0, 0.0],
    )

    with pytest.raises(ValueError):
        evaluator.evaluate("")


def test_semantic_similarity_rejects_zero_vector():
    evaluator = SemanticSimilarityEvaluator(
        expected="database",
        embedding_function=lambda text: [0.0, 0.0],
    )

    with pytest.raises(ValueError):
        evaluator.evaluate("database")


def test_semantic_similarity_rejects_invalid_threshold():
    with pytest.raises(ValueError):
        SemanticSimilarityEvaluator(
            expected="database",
            embedding_function=fake_embedding,
            threshold=1.5,
        )
