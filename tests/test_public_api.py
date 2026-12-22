
def test_public_api_imports():
    from agenttest import (
        Agent,
        AgentTestConfig,
        ExecutionResult,
        Executor,
        Trace,
        TraceCollector,
        TraceEvent,
        TraceStats,
    )

    assert Agent is not None
    assert AgentTestConfig is not None
    assert ExecutionResult is not None
    assert Executor is not None
    assert Trace is not None
    assert TraceCollector is not None
    assert TraceEvent is not None
    assert TraceStats is not None

def test_testing_components_import_from_public_api():
    from agenttest import (
        AssertionResult,
        SuiteResult,
        TestCase,
        TestResult,
        TestRunner,
        TestSuite,
    )

    assert TestCase is not None
    assert TestResult is not None
    assert TestRunner is not None
    assert TestSuite is not None
    assert SuiteResult is not None
    assert AssertionResult is not None

def test_all_assertions_are_available_from_public_api():
    from agenttest import (
        ApproximateAssertion,
        ContainsAssertion,
        CustomAssertion,
        EmptyAssertion,
        EqualsAssertion,
        GreaterThanAssertion,
        JSONAssertion,
        LengthAssertion,
        LessThanAssertion,
        NotContainsAssertion,
        NotEmptyAssertion,
        NumericAssertion,
        PydanticModelAssertion,
        RegexAssertion,
        TypeAssertion,
    )

    assert EqualsAssertion is not None
    assert ContainsAssertion is not None
    assert NotContainsAssertion is not None
    assert RegexAssertion is not None
    assert JSONAssertion is not None
    assert PydanticModelAssertion is not None
    assert NumericAssertion is not None
    assert ApproximateAssertion is not None
    assert TypeAssertion is not None
    assert LengthAssertion is not None
    assert EmptyAssertion is not None
    assert NotEmptyAssertion is not None
    assert GreaterThanAssertion is not None
    assert LessThanAssertion is not None
    assert CustomAssertion is not None

def test_composite_assertions_public_imports():
    from agenttest import (
        AllOfAssertion,
        AnyOfAssertion,
        NotAssertion,
    )

    assert AllOfAssertion is not None
    assert AnyOfAssertion is not None
    assert NotAssertion is not None


def test_evaluation_classes_are_available_from_root():
    from agenttest import (
        CorrectnessEvaluator,
        EvaluationResult,
        EvaluationSuite,
        EvaluationSuiteResult,
        Evaluator,
        LLMJudgeEvaluator,
        SemanticSimilarityEvaluator,
    )

    assert Evaluator is not None
    assert EvaluationResult is not None
    assert EvaluationSuite is not None
    assert EvaluationSuiteResult is not None
    assert SemanticSimilarityEvaluator is not None
    assert LLMJudgeEvaluator is not None
    assert CorrectnessEvaluator is not None


def test_analysis_classes_are_available_from_root():
    from agenttest import (
        AgentAnalyzer,
        AnalysisFinding,
        AnalysisReport,
    )

    assert AgentAnalyzer is not None
    assert AnalysisFinding is not None
    assert AnalysisReport is not None


def test_performance_classes_are_available_from_root():
    from agenttest import (
        BenchmarkResult,
        PerformanceResult,
        PerformanceRunner,
    )

    assert PerformanceResult is not None
    assert PerformanceRunner is not None
    assert BenchmarkResult is not None


def test_all_exports_are_unique():
    import agenttest

    assert len(agenttest.__all__) == len(set(agenttest.__all__))


def test_all_exports_exist():
    import agenttest

    for name in agenttest.__all__:
        assert hasattr(agenttest, name), f"Missing public export: {name}"
