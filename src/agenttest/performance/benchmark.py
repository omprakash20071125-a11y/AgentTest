
from dataclasses import dataclass, field

from agenttest.performance.runner import PerformanceResult


@dataclass
class BenchmarkResult:
    """Aggregates multiple performance test results."""

    name: str
    results: list[PerformanceResult] = field(default_factory=list)

    @property
    def total_runs(self) -> int:
        return sum(result.iterations for result in self.results)

    @property
    def successful_runs(self) -> int:
        return sum(result.successful_runs for result in self.results)

    @property
    def failed_runs(self) -> int:
        return sum(result.failed_runs for result in self.results)

    @property
    def success_rate(self) -> float:
        if self.total_runs == 0:
            return 0.0

        return self.successful_runs / self.total_runs * 100

    @property
    def average_duration(self) -> float:
        durations = [
            duration
            for result in self.results
            for duration in result.durations
        ]

        if not durations:
            return 0.0

        return sum(durations) / len(durations)

    @property
    def p95(self) -> float:
        durations = sorted(
            duration
            for result in self.results
            for duration in result.durations
        )

        if not durations:
            return 0.0

        position = (len(durations) - 1) * 0.95
        lower = int(position)
        upper = min(lower + 1, len(durations) - 1)
        weight = position - lower

        return durations[lower] * (1 - weight) + durations[upper] * weight

    def add_result(self, result: PerformanceResult) -> None:
        if not isinstance(result, PerformanceResult):
            raise TypeError("result must be a PerformanceResult.")

        self.results.append(result)


    def to_dict(self) -> dict:
        """Export aggregated benchmark results."""
        return {
            "name": self.name,
            "total_runs": self.total_runs,
            "successful_runs": self.successful_runs,
            "failed_runs": self.failed_runs,
            "success_rate": self.success_rate,
            "average_duration": self.average_duration,
            "p95": self.p95,
            "results": [
                result.to_dict()
                for result in self.results
            ],
        }


    def to_json(self, indent: int = 2) -> str:
        """Export benchmark results as JSON."""
        import json
        return json.dumps(self.to_dict(), indent=indent)
