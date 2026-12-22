import json

import pytest

from agenttest.analysis.report import AnalysisFinding, AnalysisReport


def create_finding(severity="warning"):
    return AnalysisFinding(
        category="latency",
        severity=severity,
        message="Execution was slow.",
        recommendation="Investigate slow operations.",
        trace_id="trace-123",
        details={"duration": 4.5},
    )


def test_analysis_finding_creation():
    finding = create_finding()

    assert finding.category == "latency"
    assert finding.severity == "warning"
    assert finding.trace_id == "trace-123"


@pytest.mark.parametrize("severity", ["invalid", "", "error"])
def test_analysis_finding_rejects_invalid_severity(severity):
    with pytest.raises(ValueError):
        create_finding(severity)


def test_analysis_finding_rejects_empty_category():
    with pytest.raises(ValueError):
        AnalysisFinding(
            category="",
            severity="warning",
            message="Slow execution",
            recommendation="Investigate.",
        )


def test_analysis_finding_rejects_invalid_details():
    with pytest.raises(TypeError):
        AnalysisFinding(
            category="latency",
            severity="warning",
            message="Slow execution",
            recommendation="Investigate.",
            details=["invalid"],
        )


def test_analysis_report_counts_findings():
    report = AnalysisReport([
        create_finding("warning"),
        create_finding("critical"),
        create_finding("info"),
        create_finding("warning"),
    ])

    assert report.total_findings == 4
    assert report.critical_count == 1
    assert report.warning_count == 2
    assert report.info_count == 1


def test_analysis_report_add_finding():
    report = AnalysisReport()
    report.add_finding(create_finding())

    assert report.total_findings == 1


def test_analysis_report_rejects_invalid_finding():
    report = AnalysisReport()

    with pytest.raises(TypeError):
        report.add_finding("invalid")


def test_analysis_report_rejects_invalid_initial_findings():
    with pytest.raises(TypeError):
        AnalysisReport(["invalid"])


def test_analysis_finding_to_dict():
    finding = create_finding()
    data = finding.to_dict()

    assert data["category"] == "latency"
    assert data["severity"] == "warning"
    assert data["details"]["duration"] == 4.5


def test_analysis_report_json_export():
    report = AnalysisReport([create_finding()])

    data = json.loads(report.to_json())

    assert data["total_findings"] == 1
    assert data["warning_count"] == 1
    assert data["findings"][0]["category"] == "latency"


import pytest

from agenttest.analysis import AgentAnalyzer
from agenttest.tracing.collector import TraceCollector
from agenttest.tracing.events import TraceEvent


def test_analyzer_returns_empty_report_for_empty_collector():
    report = AgentAnalyzer().analyze(TraceCollector())

    assert report.total_findings == 0


def test_analyzer_rejects_invalid_collector():
    with pytest.raises(TypeError):
        AgentAnalyzer().analyze("invalid")


@pytest.mark.parametrize(
    "kwargs",
    [
        {"slow_threshold": -1},
        {"slow_threshold": float("inf")},
        {"failure_rate_threshold": -1},
        {"failure_rate_threshold": 101},
        {"failure_rate_threshold": float("nan")},
    ],
)
def test_analyzer_rejects_invalid_thresholds(kwargs):
    with pytest.raises(ValueError):
        AgentAnalyzer(**kwargs)


def test_analyzer_detects_failed_execution():
    collector = TraceCollector()
    trace = collector.start_trace("research_agent")

    trace.events.append(
        TraceEvent(
            event_type="agent.failed",
            data={
                "error": "API unavailable",
                "error_type": "ConnectionError",
            },
        )
    )

    report = AgentAnalyzer().analyze(collector)

    finding = next(
        finding for finding in report.findings
        if finding.category == "execution_failure"
    )

    assert finding.severity == "critical"
    assert finding.trace_id == trace.trace_id


def test_analyzer_detects_failed_tool_call():
    collector = TraceCollector()
    trace = collector.start_trace("research_agent")

    trace.events.append(
        TraceEvent(
            event_type="tool.failed",
            data={
                "tool_name": "search",
                "error": "Search unavailable",
            },
        )
    )

    report = AgentAnalyzer().analyze(collector)

    assert any(
        finding.category == "tool_failure"
        for finding in report.findings
    )


def test_analyzer_detects_failed_llm_call():
    collector = TraceCollector()
    trace = collector.start_trace("research_agent")

    trace.events.append(
        TraceEvent(
            event_type="llm.failed",
            data={
                "provider": "example",
                "model": "example-model",
                "error": "Rate limit exceeded",
            },
        )
    )

    report = AgentAnalyzer().analyze(collector)

    assert any(
        finding.category == "llm_failure"
        for finding in report.findings
    )


def test_analyzer_detects_high_failure_rate():
    collector = TraceCollector()

    for _ in range(4):
        trace = collector.start_trace("research_agent")
        trace.events.append(
            TraceEvent(
                event_type="agent.failed",
                data={"error": "Execution failed"},
            )
        )

    collector.start_trace("research_agent")

    report = AgentAnalyzer(
        failure_rate_threshold=50
    ).analyze(collector)

    finding = next(
        finding for finding in report.findings
        if finding.category == "failure_rate"
    )

    assert finding.severity == "critical"
    assert finding.details["failure_rate"] == 80.0


from agenttest.performance.benchmark import BenchmarkResult
from agenttest.performance.runner import PerformanceResult


def test_analyzer_detects_performance_failure_rate():
    result = PerformanceResult(
        agent_name="research_agent",
        iterations=10,
        successful_runs=6,
        failed_runs=4,
        durations=[0.5] * 6,
    )

    report = AgentAnalyzer().analyze_performance(result)

    assert any(
        finding.category == "performance_failure_rate"
        for finding in report.findings
    )


def test_analyzer_detects_average_latency():
    result = PerformanceResult(
        agent_name="research_agent",
        iterations=3,
        successful_runs=3,
        durations=[3.0, 4.0, 5.0],
    )

    report = AgentAnalyzer(slow_threshold=2.0).analyze_performance(result)

    assert any(
        finding.category == "average_latency"
        for finding in report.findings
    )


def test_analyzer_detects_p95_latency():
    result = PerformanceResult(
        agent_name="research_agent",
        iterations=3,
        successful_runs=3,
        durations=[0.1, 0.2, 5.0],
    )

    report = AgentAnalyzer(slow_threshold=2.0).analyze_performance(result)

    assert any(
        finding.category == "p95_latency"
        for finding in report.findings
    )


def test_analyzer_supports_benchmark_results():
    benchmark = BenchmarkResult(name="research_benchmark")

    benchmark.add_result(
        PerformanceResult(
            agent_name="research_agent",
            iterations=2,
            successful_runs=2,
            durations=[3.0, 4.0],
        )
    )

    report = AgentAnalyzer(slow_threshold=2.0).analyze_performance(
        benchmark
    )

    assert report.total_findings >= 1


def test_analyzer_returns_empty_report_for_empty_benchmark():
    benchmark = BenchmarkResult(name="empty_benchmark")

    report = AgentAnalyzer().analyze_performance(benchmark)

    assert report.total_findings == 0


def test_analyzer_rejects_invalid_performance_input():
    with pytest.raises(TypeError):
        AgentAnalyzer().analyze_performance("invalid")


def test_report_to_markdown_contains_summary():
    report = AnalysisReport()

    report.add_finding(
        AnalysisFinding(
            category="latency",
            severity="warning",
            message="Agent execution was slow.",
            recommendation="Optimize the agent execution.",
        )
    )

    markdown = report.to_markdown()

    assert "# AgentTest Analysis Report" in markdown
    assert "Total findings: 1" in markdown
    assert "Warnings: 1" in markdown
    assert "Agent execution was slow." in markdown
    assert "Optimize the agent execution." in markdown


def test_report_to_markdown_includes_trace_id():
    report = AnalysisReport()

    report.add_finding(
        AnalysisFinding(
            category="execution_failure",
            severity="critical",
            message="Agent execution failed.",
            recommendation="Inspect the execution error.",
            trace_id="trace-123",
        )
    )

    markdown = report.to_markdown()

    assert "trace-123" in markdown


def test_report_to_markdown_includes_details():
    report = AnalysisReport()

    report.add_finding(
        AnalysisFinding(
            category="latency",
            severity="warning",
            message="Execution was slow.",
            recommendation="Optimize execution.",
            details={"duration": 3.5, "threshold": 2.0},
        )
    )

    markdown = report.to_markdown()

    assert "```json" in markdown
    assert '"duration": 3.5' in markdown
    assert '"threshold": 2.0' in markdown


def test_empty_report_to_markdown():
    report = AnalysisReport()

    markdown = report.to_markdown()

    assert "Total findings: 0" in markdown
    assert "No issues detected." in markdown
