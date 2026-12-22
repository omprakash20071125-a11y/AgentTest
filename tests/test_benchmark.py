
import pytest

from agenttest.performance.runner import PerformanceResult
from agenttest.performance.benchmark import BenchmarkResult


def test_benchmark_aggregates_multiple_results():
    first = PerformanceResult(
        agent_name="agent",
        iterations=2,
        successful_runs=2,
        durations=[0.1, 0.2],
    )

    second = PerformanceResult(
        agent_name="agent",
        iterations=3,
        successful_runs=2,
        failed_runs=1,
        durations=[0.3, 0.4],
    )

    benchmark = BenchmarkResult(name="agent_benchmark")
    benchmark.add_result(first)
    benchmark.add_result(second)

    assert benchmark.total_runs == 5
    assert benchmark.successful_runs == 4
    assert benchmark.failed_runs == 1
    assert benchmark.success_rate == 80.0
    assert benchmark.average_duration == pytest.approx(0.25)


def test_benchmark_calculates_p95():
    result = PerformanceResult(
        agent_name="agent",
        iterations=5,
        successful_runs=5,
        durations=[1, 2, 3, 4, 5],
    )

    benchmark = BenchmarkResult(name="latency")
    benchmark.add_result(result)

    assert benchmark.p95 == pytest.approx(4.8)


def test_benchmark_handles_empty_results():
    benchmark = BenchmarkResult(name="empty")

    assert benchmark.total_runs == 0
    assert benchmark.success_rate == 0
    assert benchmark.average_duration == 0
    assert benchmark.p95 == 0


def test_benchmark_rejects_invalid_result():
    benchmark = BenchmarkResult(name="invalid")

    with pytest.raises(TypeError):
        benchmark.add_result("invalid")


import json


def test_performance_result_json_export():
    result = PerformanceResult(
        agent_name="research_agent",
        iterations=2,
        successful_runs=2,
        durations=[0.1, 0.2],
    )

    data = json.loads(result.to_json())

    assert data["agent_name"] == "research_agent"
    assert data["latency"]["average"] == pytest.approx(0.15)
    assert data["latency"]["p95"] == pytest.approx(0.195)


def test_benchmark_json_export():
    result = PerformanceResult(
        agent_name="research_agent",
        iterations=1,
        successful_runs=1,
        durations=[0.2],
    )

    benchmark = BenchmarkResult(name="research")
    benchmark.add_result(result)

    data = json.loads(benchmark.to_json())

    assert data["name"] == "research"
    assert data["total_runs"] == 1
    assert len(data["results"]) == 1
