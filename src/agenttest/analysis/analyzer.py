import math

from agenttest.analysis.report import AnalysisFinding, AnalysisReport
from agenttest.performance.benchmark import BenchmarkResult
from agenttest.performance.runner import PerformanceResult
from agenttest.tracing.collector import TraceCollector


class AgentAnalyzer:
    """Analyzes recorded agent traces and generates diagnostic findings."""

    def __init__(
        self,
        slow_threshold: float = 2.0,
        failure_rate_threshold: float = 20.0,
    ):
        for name, value in (
            ("slow_threshold", slow_threshold),
            ("failure_rate_threshold", failure_rate_threshold),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value < 0
            ):
                raise ValueError(f"{name} must be a finite non-negative number.")

        if failure_rate_threshold > 100:
            raise ValueError("failure_rate_threshold cannot exceed 100.")

        self.slow_threshold = float(slow_threshold)
        self.failure_rate_threshold = float(failure_rate_threshold)

    def analyze(self, collector: TraceCollector) -> AnalysisReport:
        if not isinstance(collector, TraceCollector):
            raise TypeError("collector must be a TraceCollector instance.")

        report = AnalysisReport()
        traces = collector.get_all_traces()

        if not traces:
            return report

        for trace in traces:
            # Detect failed agent executions.
            if trace.status == "failed":
                report.add_finding(
                    AnalysisFinding(
                        category="execution_failure",
                        severity="critical",
                        message=f"Agent '{trace.agent_name}' execution failed.",
                        recommendation=(
                            "Inspect the recorded error and relevant trace "
                            "events to identify what failed."
                        ),
                        trace_id=trace.trace_id,
                        details={
                            "error": trace.error,
                            "error_type": trace.error_type,
                        },
                    )
                )

            # Detect slow executions.
            duration = trace.duration

            if duration is not None and duration > self.slow_threshold:
                report.add_finding(
                    AnalysisFinding(
                        category="latency",
                        severity="warning",
                        message=(
                            f"Agent '{trace.agent_name}' took "
                            f"{duration:.3f}s to execute."
                        ),
                        recommendation=(
                            "Inspect slow tool calls, LLM requests, and "
                            "external dependencies."
                        ),
                        trace_id=trace.trace_id,
                        details={
                            "duration": duration,
                            "threshold": self.slow_threshold,
                        },
                    )
                )

            # Detect failed tool and LLM calls.
            for event in trace.events:
                if event.event_type == "tool.failed":
                    report.add_finding(
                        AnalysisFinding(
                            category="tool_failure",
                            severity="warning",
                            message=(
                                f"Tool call failed in agent "
                                f"'{trace.agent_name}'."
                            ),
                            recommendation=(
                                "Inspect the tool error and validate its "
                                "input, availability, and response."
                            ),
                            trace_id=trace.trace_id,
                            details=dict(event.data),
                        )
                    )

                elif event.event_type == "llm.failed":
                    report.add_finding(
                        AnalysisFinding(
                            category="llm_failure",
                            severity="warning",
                            message=(
                                f"LLM call failed in agent "
                                f"'{trace.agent_name}'."
                            ),
                            recommendation=(
                                "Inspect the LLM error, provider availability, "
                                "request configuration, and rate limits."
                            ),
                            trace_id=trace.trace_id,
                            details=dict(event.data),
                        )
                    )

        # Detect an unusually high overall failure rate.
        failure_rate = collector.failure_count / collector.total_traces * 100

        if failure_rate > self.failure_rate_threshold:
            report.add_finding(
                AnalysisFinding(
                    category="failure_rate",
                    severity="critical",
                    message=(
                        f"Agent executions have a failure rate of "
                        f"{failure_rate:.2f}%."
                    ),
                    recommendation=(
                        "Investigate recurring execution failures before "
                        "increasing agent traffic."
                    ),
                    details={
                        "failure_rate": failure_rate,
                        "threshold": self.failure_rate_threshold,
                        "total_traces": collector.total_traces,
                        "failed_traces": collector.failure_count,
                    },
                )
            )

        return report


    def analyze_performance(
        self,
        performance: PerformanceResult | BenchmarkResult,
    ) -> AnalysisReport:
        """Analyze performance results and generate findings."""

        if not isinstance(performance, (PerformanceResult, BenchmarkResult)):
            raise TypeError(
                "performance must be a PerformanceResult or BenchmarkResult."
            )

        report = AnalysisReport()

        if isinstance(performance, PerformanceResult):
            name = performance.agent_name
            total_runs = performance.iterations
            failed_runs = performance.failed_runs
            average_duration = performance.average_duration
            p95 = performance.p95
        else:
            name = performance.name
            total_runs = performance.total_runs
            failed_runs = performance.failed_runs
            average_duration = performance.average_duration
            p95 = performance.p95

        if total_runs == 0:
            return report

        failure_rate = failed_runs / total_runs * 100

        if failure_rate > self.failure_rate_threshold:
            report.add_finding(
                AnalysisFinding(
                    category="performance_failure_rate",
                    severity="critical",
                    message=(
                        f"'{name}' has a performance-test failure rate "
                        f"of {failure_rate:.2f}%."
                    ),
                    recommendation=(
                        "Investigate failed executions and identify "
                        "recurring errors."
                    ),
                    details={
                        "total_runs": total_runs,
                        "failed_runs": failed_runs,
                        "failure_rate": failure_rate,
                        "threshold": self.failure_rate_threshold,
                    },
                )
            )

        if average_duration > self.slow_threshold:
            report.add_finding(
                AnalysisFinding(
                    category="average_latency",
                    severity="warning",
                    message=(
                        f"'{name}' has an average execution latency "
                        f"of {average_duration:.3f}s."
                    ),
                    recommendation=(
                        "Investigate expensive operations and external "
                        "service response times."
                    ),
                    details={
                        "average_duration": average_duration,
                        "threshold": self.slow_threshold,
                    },
                )
            )

        if p95 > self.slow_threshold:
            report.add_finding(
                AnalysisFinding(
                    category="p95_latency",
                    severity="warning",
                    message=(
                        f"'{name}' has a p95 latency of {p95:.3f}s."
                    ),
                    recommendation=(
                        "Investigate unusually slow executions and "
                        "potential latency spikes."
                    ),
                    details={
                        "p95": p95,
                        "threshold": self.slow_threshold,
                    },
                )
            )

        return report
