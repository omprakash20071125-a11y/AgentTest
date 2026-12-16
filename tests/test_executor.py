
import asyncio

import pytest

from agenttest.core.agent import Agent
from agenttest.core.executor import Executor
from agenttest.tracing.collector import TraceCollector


# -------------------------
# Sample Agents
# -------------------------

def sample_agent(prompt):
    return f"Processed: {prompt}"


def failing_agent(prompt):
    raise ValueError("Agent execution failed")


async def async_sample_agent(prompt):
    await asyncio.sleep(0.1)
    return f"Async processed: {prompt}"


async def failing_async_agent(prompt):
    await asyncio.sleep(0.1)
    raise ValueError("Async agent execution failed")


# -------------------------
# Synchronous Execution
# -------------------------

def test_executor_runs_agent():
    agent = Agent.from_callable(sample_agent)
    executor = Executor()

    result = executor.execute(agent, "Hello AgentTest")

    assert result.output == "Processed: Hello AgentTest"
    assert result.success is True
    assert result.duration >= 0
    assert result.error is None
    assert result.trace_id is not None


def test_executor_handles_agent_failure():
    agent = Agent.from_callable(failing_agent)
    executor = Executor()

    result = executor.execute(agent, "Hello AgentTest")

    assert result.success is False
    assert result.output is None
    assert result.error == "Agent execution failed"
    assert result.duration >= 0
    assert result.trace_id is not None


# -------------------------
# Asynchronous Execution
# -------------------------

@pytest.mark.asyncio
async def test_executor_runs_async_agent():
    agent = Agent.from_callable(async_sample_agent)
    executor = Executor()

    result = await executor.execute_async(
        agent,
        "Hello AgentTest"
    )

    assert result.output == "Async processed: Hello AgentTest"
    assert result.success is True
    assert result.duration >= 0
    assert result.error is None
    assert result.trace_id is not None


@pytest.mark.asyncio
async def test_executor_handles_async_failure():
    agent = Agent.from_callable(failing_async_agent)
    executor = Executor()

    result = await executor.execute_async(
        agent,
        "Hello AgentTest"
    )

    assert result.success is False
    assert result.output is None
    assert result.error == "Async agent execution failed"
    assert result.duration >= 0
    assert result.trace_id is not None


# -------------------------
# Tracing Integration
# -------------------------

def test_executor_records_successful_trace():
    collector = TraceCollector()
    executor = Executor(collector=collector)
    agent = Agent.from_callable(sample_agent)

    result = executor.execute(agent, "Hello AgentTest")

    trace = collector.get_trace(result.trace_id)

    assert trace is not None
    assert len(trace.events) == 2

    assert trace.events[0].event_type == "agent.started"
    assert trace.events[0].data["agent_name"] == "sample_agent"

    assert trace.events[1].event_type == "agent.completed"


def test_executor_records_failed_trace():
    collector = TraceCollector()
    executor = Executor(collector=collector)
    agent = Agent.from_callable(failing_agent)

    result = executor.execute(agent, "Hello AgentTest")

    trace = collector.get_trace(result.trace_id)

    assert trace is not None
    assert len(trace.events) == 2

    assert trace.events[0].event_type == "agent.started"
    assert trace.events[1].event_type == "agent.failed"

    assert trace.events[1].data["error"] == "Agent execution failed"


def test_collector_stores_multiple_traces():
    collector = TraceCollector()
    executor = Executor(collector=collector)
    agent = Agent.from_callable(sample_agent)

    first_result = executor.execute(agent, "First prompt")
    second_result = executor.execute(agent, "Second prompt")

    assert first_result.trace_id != second_result.trace_id
    assert len(collector.get_all_traces()) == 2


def test_executor_records_input_in_trace():
    collector = TraceCollector()
    executor = Executor(collector=collector)
    agent = Agent.from_callable(sample_agent)

    result = executor.execute(agent, "Explain RAG")

    trace = collector.get_trace(result.trace_id)

    assert trace is not None
    assert trace.events[0].data["input"] == "Explain RAG"


def test_executor_records_output_in_trace():
    collector = TraceCollector()
    executor = Executor(collector=collector)
    agent = Agent.from_callable(sample_agent)

    result = executor.execute(agent, "Explain RAG")

    trace = collector.get_trace(result.trace_id)

    assert trace is not None
    assert trace.events[1].data["output"] == "Processed: Explain RAG"
