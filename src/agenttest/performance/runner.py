
import asyncio
import json
import statistics
from dataclasses import dataclass, field

from agenttest.core.agent import Agent
from agenttest.core.executor import Executor


@dataclass
class PerformanceResult:
    """Stores the results of repeated agent executions."""

    agent_name: str
    iterations: int
    successful_runs: int = 0
    failed_runs: int = 0
    durations: list[float] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        if self.iterations == 0:
            return 0.0
        return self.successful_runs / self.iterations * 100

    @property
    def failure_rate(self) -> float:
        if self.iterations == 0:
            return 0.0
        return self.failed_runs / self.iterations * 100

    @property
    def average_duration(self) -> float:
        return statistics.mean(self.durations) if self.durations else 0.0

    @property
    def min_duration(self) -> float:
        return min(self.durations) if self.durations else 0.0

    @property
    def max_duration(self) -> float:
        return max(self.durations) if self.durations else 0.0

    @property
    def median_duration(self) -> float:
        return statistics.median(self.durations) if self.durations else 0.0

    def percentile(self, percentile: float) -> float:
        if (
            isinstance(percentile, bool)
            or not isinstance(percentile, (int, float))
            or not 0 <= percentile <= 100
        ):
            raise ValueError("percentile must be between 0 and 100.")

        if not self.durations:
            return 0.0

        values = sorted(self.durations)

        if len(values) == 1:
            return values[0]

        position = (len(values) - 1) * percentile / 100
        lower = int(position)
        upper = min(lower + 1, len(values) - 1)
        weight = position - lower

        return values[lower] * (1 - weight) + values[upper] * weight

    @property
    def p90(self) -> float:
        return self.percentile(90)

    @property
    def p95(self) -> float:
        return self.percentile(95)

    @property
    def p99(self) -> float:
        return self.percentile(99)

    def to_dict(self) -> dict:
        return {
            "agent_name": self.agent_name,
            "iterations": self.iterations,
            "successful_runs": self.successful_runs,
            "failed_runs": self.failed_runs,
            "success_rate": self.success_rate,
            "failure_rate": self.failure_rate,
            "durations": self.durations,
            "latency": {
                "average": self.average_duration,
                "minimum": self.min_duration,
                "maximum": self.max_duration,
                "median": self.median_duration,
                "p90": self.p90,
                "p95": self.p95,
                "p99": self.p99,
            },
            "errors": self.errors,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


class PerformanceRunner:
    """Runs agents repeatedly to measure execution performance."""

    def __init__(self, executor: Executor | None = None):
        self.executor = executor or Executor()

    def run(
        self,
        agent: Agent,
        prompt: str,
        iterations: int = 10,
    ) -> PerformanceResult:

        if isinstance(iterations, bool) or not isinstance(iterations, int):
            raise ValueError("iterations must be a positive integer.")

        if iterations <= 0:
            raise ValueError("iterations must be a positive integer.")

        result = PerformanceResult(agent_name=agent.name, iterations=iterations)

        for _ in range(iterations):
            execution = self.executor.execute(agent, prompt)

            if execution.success:
                result.successful_runs += 1
                result.durations.append(execution.duration)
            else:
                result.failed_runs += 1
                result.errors.append(execution.error or "Unknown error")

        return result

    async def run_async(
        self,
        agent: Agent,
        prompt: str,
        iterations: int = 10,
        concurrency: int = 5,
    ) -> PerformanceResult:

        if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations <= 0:
            raise ValueError("iterations must be a positive integer.")

        if isinstance(concurrency, bool) or not isinstance(concurrency, int) or concurrency <= 0:
            raise ValueError("concurrency must be a positive integer.")

        result = PerformanceResult(agent_name=agent.name, iterations=iterations)
        semaphore = asyncio.Semaphore(concurrency)

        async def execute_once():
            async with semaphore:
                return await self.executor.execute_async(agent, prompt)

        executions = await asyncio.gather(
            *(execute_once() for _ in range(iterations))
        )

        for execution in executions:
            if execution.success:
                result.successful_runs += 1
                result.durations.append(execution.duration)
            else:
                result.failed_runs += 1
                result.errors.append(execution.error or "Unknown error")

        return result
