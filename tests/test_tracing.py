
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
