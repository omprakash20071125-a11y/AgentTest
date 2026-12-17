from dataclasses import dataclass


@dataclass(frozen=True)
class TraceStats:
    """Stores aggregated statistics for agent executions."""

    total_traces: int
    success_count: int
    failure_count: int
    success_rate: float
    average_duration: float
