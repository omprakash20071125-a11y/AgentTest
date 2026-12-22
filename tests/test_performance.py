
import pytest

from agenttest.core.agent import Agent
from agenttest.performance.runner import PerformanceRunner


def test_performance_runner_executes_agent_multiple_times():
    calls = []

    def agent_fn(prompt):
        calls.append(prompt)
        return "Success"

    agent = Agent.from_callable(agent_fn)
    runner = PerformanceRunner()

    result = runner.run(agent, "Hello", iterations=5)

    assert len(calls) == 5
    assert result.iterations == 5
    assert result.successful_runs == 5
    assert result.failed_runs == 0
    assert len(result.durations) == 5


def test_performance_runner_tracks_failures():
    calls = 0

    def agent_fn(prompt):
        nonlocal calls
        calls += 1

        if calls == 2:
            raise RuntimeError("Agent failed")

        return "Success"

    agent = Agent.from_callable(agent_fn)
    runner = PerformanceRunner()

    result = runner.run(agent, "Hello", iterations=3)

    assert result.successful_runs == 2
    assert result.failed_runs == 1
    assert len(result.durations) == 2
    assert result.errors == ["Agent failed"]


def test_performance_runner_calculates_success_rate():
    def agent_fn(prompt):
        return "Success"

    agent = Agent.from_callable(agent_fn)
    result = PerformanceRunner().run(agent, "Hello", iterations=4)

    assert result.success_rate == 100.0
    assert result.failure_rate == 0.0


@pytest.mark.parametrize("iterations", [0, -1])
def test_performance_runner_rejects_non_positive_iterations(iterations):
    agent = Agent.from_callable(lambda prompt: "Success")

    with pytest.raises(ValueError):
        PerformanceRunner().run(agent, "Hello", iterations=iterations)


@pytest.mark.parametrize("iterations", [1.5, True, "5"])
def test_performance_runner_rejects_non_integer_iterations(iterations):
    agent = Agent.from_callable(lambda prompt: "Success")

    with pytest.raises(TypeError):
        PerformanceRunner().run(agent, "Hello", iterations=iterations)


from agenttest.performance.runner import PerformanceResult


def test_performance_result_calculates_latency_statistics():
    result = PerformanceResult(
        agent_name="test_agent",
        iterations=5,
        successful_runs=5,
        durations=[0.1, 0.2, 0.3, 0.4, 0.5],
    )

    assert result.average_duration == pytest.approx(0.3)
    assert result.min_duration == 0.1
    assert result.max_duration == 0.5
    assert result.median_duration == 0.3


def test_performance_result_calculates_percentiles():
    result = PerformanceResult(
        agent_name="test_agent",
        iterations=5,
        successful_runs=5,
        durations=[1, 2, 3, 4, 5],
    )

    assert result.percentile(0) == 1
    assert result.percentile(50) == 3
    assert result.percentile(100) == 5
    assert result.p90 == pytest.approx(4.6)
    assert result.p95 == pytest.approx(4.8)
    assert result.p99 == pytest.approx(4.96)


@pytest.mark.parametrize("percentile", [-1, 101, True, "90"])
def test_performance_result_rejects_invalid_percentiles(percentile):
    result = PerformanceResult(
        agent_name="test_agent",
        iterations=1,
    )

    with pytest.raises(ValueError):
        result.percentile(percentile)


def test_performance_result_handles_empty_durations():
    result = PerformanceResult(
        agent_name="test_agent",
        iterations=3,
        failed_runs=3,
    )

    assert result.average_duration == 0
    assert result.min_duration == 0
    assert result.max_duration == 0
    assert result.median_duration == 0
    assert result.p95 == 0


import asyncio


@pytest.mark.asyncio
async def test_performance_runner_supports_concurrent_execution():
    active = 0
    maximum_active = 0

    async def agent_fn(prompt):
        nonlocal active, maximum_active

        active += 1
        maximum_active = max(maximum_active, active)

        await asyncio.sleep(0.02)

        active -= 1
        return "Success"

    agent = Agent.from_callable(agent_fn)
    runner = PerformanceRunner()

    result = await runner.run_async(
        agent,
        "Hello",
        iterations=10,
        concurrency=3,
    )

    assert result.successful_runs == 10
    assert result.failed_runs == 0
    assert len(result.durations) == 10
    assert maximum_active == 3


@pytest.mark.asyncio
async def test_performance_runner_tracks_concurrent_failures():
    calls = 0

    async def agent_fn(prompt):
        nonlocal calls
        calls += 1

        if calls % 2 == 0:
            raise RuntimeError("Agent failed")

        await asyncio.sleep(0.01)
        return "Success"

    agent = Agent.from_callable(agent_fn)
    result = await PerformanceRunner().run_async(
        agent,
        "Hello",
        iterations=6,
        concurrency=2,
    )

    assert result.successful_runs == 3
    assert result.failed_runs == 3
    assert len(result.errors) == 3


@pytest.mark.asyncio
async def test_performance_runner_rejects_invalid_concurrency():
    agent = Agent.from_callable(lambda prompt: "Success")
    runner = PerformanceRunner()

    with pytest.raises(ValueError):
        await runner.run_async(
            agent,
            "Hello",
            iterations=5,
            concurrency=0,
        )
