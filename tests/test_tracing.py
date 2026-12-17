
from agenttest.core.agent import Agent
from agenttest.core.executor import Executor
from agenttest.tracing.collector import TraceCollector


def successful_agent(prompt):
    return f"Processed: {prompt}"


def failing_agent(prompt):
    raise ValueError("Agent failed")


def test_collector_filters_failed_traces():
    collector = TraceCollector()
    executor = Executor(collector=collector)

    executor.execute(
        Agent.from_callable(successful_agent),
        "Hello"
    )

    executor.execute(
        Agent.from_callable(failing_agent),
        "Hello"
    )

    failed = collector.get_failed_traces()

    assert len(failed) == 1
    assert failed[0].agent_name == "failing_agent"


def test_collector_filters_completed_traces():
    collector = TraceCollector()
    executor = Executor(collector=collector)

    executor.execute(
        Agent.from_callable(successful_agent),
        "Hello"
    )

    completed = collector.get_completed_traces()

    assert len(completed) == 1
    assert completed[0].status == "completed"


def test_collector_filters_by_agent():
    collector = TraceCollector()
    executor = Executor(collector=collector)

    executor.execute(
        Agent.from_callable(successful_agent),
        "First"
    )

    executor.execute(
        Agent.from_callable(failing_agent),
        "Second"
    )

    traces = collector.get_traces_by_agent("successful_agent")

    assert len(traces) == 1
    assert traces[0].agent_name == "successful_agent"


def test_collector_clear():
    collector = TraceCollector()
    executor = Executor(collector=collector)

    executor.execute(
        Agent.from_callable(successful_agent),
        "Hello"
    )

    collector.clear()

    assert collector.get_all_traces() == []


def test_trace_returns_error_type_when_failed():
    from agenttest.tracing.events import TraceEvent
    from agenttest.tracing.trace import Trace

    trace = Trace(agent_name="TestAgent")

    trace.add_event(
        TraceEvent(
            event_type="agent.failed",
            data={
                "error": "Connection lost",
                "error_type": "ConnectionError"
            }
        )
    )

    assert trace.error_type == "ConnectionError"


def test_trace_returns_none_when_not_failed():
    from agenttest.tracing.trace import Trace

    trace = Trace(agent_name="TestAgent")

    assert trace.error_type is None


def test_trace_returns_error_message_when_failed():
    from agenttest.tracing.events import TraceEvent
    from agenttest.tracing.trace import Trace

    trace = Trace(agent_name="TestAgent")

    trace.add_event(
        TraceEvent(
            event_type="agent.failed",
            data={
                "error": "Connection lost",
                "error_type": "ConnectionError"
            }
        )
    )

    assert trace.error == "Connection lost"


def test_collector_success_rate():
    from agenttest.tracing.collector import TraceCollector
    from agenttest.tracing.events import TraceEvent

    collector = TraceCollector()

    completed = collector.start_trace("Agent")
    completed.add_event(
        TraceEvent(event_type="agent.completed")
    )

    failed = collector.start_trace("Agent")
    failed.add_event(
        TraceEvent(event_type="agent.failed")
    )

    assert collector.total_traces == 2
    assert collector.success_count == 1
    assert collector.failure_count == 1
    assert collector.success_rate == 50.0


def test_collector_success_rate_with_no_traces():
    from agenttest.tracing.collector import TraceCollector

    collector = TraceCollector()

    assert collector.success_rate == 0.0

def test_collector_average_duration():
    from agenttest.tracing.collector import TraceCollector
    from agenttest.tracing.events import TraceEvent

    collector = TraceCollector()

    durations = [0.5, 1.0, 1.5]

    for duration in durations:
        trace = collector.start_trace("Agent")
        trace.add_event(
            TraceEvent(
                event_type="agent.completed",
                data={"duration": duration}
            )
        )

    assert collector.average_duration == 1.0


def test_collector_average_duration_with_no_traces():
    from agenttest.tracing.collector import TraceCollector

    collector = TraceCollector()

    assert collector.average_duration == 0.0

def test_collector_returns_trace_stats():
    from agenttest.tracing.collector import TraceCollector
    from agenttest.tracing.events import TraceEvent
    from agenttest.tracing.stats import TraceStats

    collector = TraceCollector()

    trace = collector.start_trace("Agent")
    trace.add_event(
        TraceEvent(
            event_type="agent.completed",
            data={"duration": 2.0}
        )
    )

    stats = collector.stats

    assert isinstance(stats, TraceStats)
    assert stats.total_traces == 1
    assert stats.success_count == 1
    assert stats.failure_count == 0
    assert stats.success_rate == 100.0
    assert stats.average_duration == 2.0
