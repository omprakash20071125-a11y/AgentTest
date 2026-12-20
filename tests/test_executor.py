
import asyncio

import pytest

from agenttest.core.agent import Agent
from agenttest.core.executor import Executor
from agenttest.tracing.collector import TraceCollector
from agenttest.core.config import AgentTestConfig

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


def test_executor_can_disable_input_capture():
    collector = TraceCollector()
    config = AgentTestConfig(capture_input=False)
    executor = Executor(collector=collector, config=config)
    agent = Agent.from_callable(sample_agent)

    result = executor.execute(agent, "Secret prompt")

    trace = collector.get_trace(result.trace_id)

    assert trace is not None
    assert trace.events[0].data["input"] is None


def test_executor_can_disable_output_capture():
    collector = TraceCollector()
    config = AgentTestConfig(capture_output=False)
    executor = Executor(collector=collector, config=config)
    agent = Agent.from_callable(sample_agent)

    result = executor.execute(agent, "Hello")

    trace = collector.get_trace(result.trace_id)

    assert trace is not None
    assert trace.events[1].data["output"] is None
    assert result.output == "Processed: Hello"


def test_executor_can_capture_neither_input_nor_output():
    collector = TraceCollector()
    config = AgentTestConfig(
        capture_input=False,
        capture_output=False
    )
    executor = Executor(collector=collector, config=config)
    agent = Agent.from_callable(sample_agent)

    result = executor.execute(agent, "Secret prompt")

    trace = collector.get_trace(result.trace_id)

    assert trace is not None
    assert trace.events[0].data["input"] is None
    assert trace.events[1].data["output"] is None
    assert result.success is True


def test_executor_captures_input_and_output_by_default():
    collector = TraceCollector()
    executor = Executor(collector=collector)
    agent = Agent.from_callable(sample_agent)

    result = executor.execute(agent, "Hello")

    trace = collector.get_trace(result.trace_id)

    assert trace is not None
    assert trace.events[0].data["input"] == "Hello"
    assert trace.events[1].data["output"] == "Processed: Hello"


def test_executor_records_error_type():
    def failing_agent(prompt: str):
        raise ValueError("Invalid input")

    agent = Agent.from_callable(failing_agent)
    executor = Executor()

    result = executor.execute(agent, "test")

    assert result.success is False
    assert result.error == "Invalid input"
    assert result.error_type == "ValueError"


async def test_executor_records_async_error_type():
    async def failing_agent(prompt: str):
        raise ConnectionError("Connection lost")

    agent = Agent.from_callable(failing_agent)
    executor = Executor()

    result = await executor.execute_async(agent, "test")

    assert result.success is False
    assert result.error == "Connection lost"
    assert result.error_type == "ConnectionError"


def test_execute_with_history():
    def conversational_agent(prompt, history):
        if "What is my name?" in prompt:
            return history[0]["content"]

        return "Nice to meet you!"

    agent = Agent.from_callable(conversational_agent)

    executor = Executor()

    history = [
        {"role": "user", "content": "My name is Rahul."},
        {"role": "assistant", "content": "Nice to meet you!"},
    ]

    result = executor.execute_with_history(
        agent,
        "What is my name?",
        history,
    )

    assert result.success is True
    assert result.output == "My name is Rahul."
    assert result.trace_id is not None


@pytest.mark.asyncio
async def test_execute_with_history_async():
    async def conversational_agent(prompt, history):
        return history[0]["content"]

    agent = Agent.from_callable(conversational_agent)

    executor = Executor()

    history = [
        {"role": "user", "content": "My name is Rahul."},
    ]

    result = await executor.execute_with_history_async(
        agent,
        "What is my name?",
        history,
    )

    assert result.success is True
    assert result.output == "My name is Rahul."
    assert result.trace_id is not None
