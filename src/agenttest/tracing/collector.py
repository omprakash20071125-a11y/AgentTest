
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
