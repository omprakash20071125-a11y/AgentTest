
from agenttest.tracing.stats import TraceStats
from agenttest.tracing.trace import Trace


class TraceCollector:
    """Collects and manages agent execution traces."""

    def __init__(self):
        self.traces: dict[str, Trace] = {}

    def start_trace(self, agent_name: str) -> Trace:
        trace = Trace(agent_name=agent_name)

        self.traces[trace.trace_id] = trace

        return trace

    def get_trace(self, trace_id: str) -> Trace | None:
        return self.traces.get(trace_id)

    def get_all_traces(self) -> list[Trace]:
        return list(self.traces.values())

    def get_failed_traces(self) -> list[Trace]:
        return [
            trace
            for trace in self.traces.values()
            if trace.status == "failed"
        ]

    def get_completed_traces(self) -> list[Trace]:
        return [
            trace
            for trace in self.traces.values()
            if trace.status == "completed"
        ]

    def get_traces_by_agent(self, agent_name: str) -> list[Trace]:
        return [
            trace
            for trace in self.traces.values()
            if trace.agent_name == agent_name
        ]

    def clear(self) -> None:
        self.traces.clear()

    @property
    def total_traces(self) -> int:
        """Return the total number of recorded executions."""
        return len(self.traces)

    @property
    def success_count(self) -> int:
        """Return the number of successful executions."""
        return len(self.get_completed_traces())

    @property
    def failure_count(self) -> int:
        """Return the number of failed executions."""
        return len(self.get_failed_traces())
    @property
    def success_rate(self) -> float:
        """Return the percentage of successful executions."""

        if self.total_traces == 0:
            return 0.0

        return (self.success_count / self.total_traces) * 100
    @property
    def average_duration(self) -> float:
        """Return the average duration of completed and failed executions."""

        durations = [
            trace.duration
            for trace in self.traces.values()
            if trace.duration is not None
        ]

        if not durations:
            return 0.0

        return sum(durations) / len(durations)
    
    @property
    def stats(self) -> TraceStats:
        """Return aggregated statistics for all collected traces."""

        return TraceStats(
            total_traces=self.total_traces,
            success_count=self.success_count,
            failure_count=self.failure_count,
            success_rate=self.success_rate,
            average_duration=self.average_duration,
        )

    
    def to_dict(self) -> dict:
        """Export all collected traces as a JSON-compatible dictionary."""
        traces = self.get_all_traces()

        return {
            "total_traces": len(traces),
            "traces": [trace.to_dict() for trace in traces],
        }


    def to_json(self, indent: int = 2) -> str:
        """Export all collected traces as a JSON string."""
        import json

        return json.dumps(self.to_dict(), indent=indent)
