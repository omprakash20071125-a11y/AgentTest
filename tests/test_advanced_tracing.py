from agenttest.tracing.events import (
    TraceEvent,
    ToolCallStartedEvent,
    ToolCallCompletedEvent,
    ToolCallFailedEvent,
    LLMCallStartedEvent,
    LLMCallCompletedEvent,
    LLMCallFailedEvent,
)


def test_generic_trace_event_still_works():
    event = TraceEvent(
        event_type="custom.event",
        data={"value": 10},
    )

    assert event.event_type == "custom.event"
    assert event.data["value"] == 10


def test_tool_call_started_event():
    event = ToolCallStartedEvent(
        tool_name="search",
        arguments={"query": "Python"},
    )

    assert event.event_type == "tool.started"
    assert event.data["tool_name"] == "search"
    assert event.data["arguments"]["query"] == "Python"
    assert event.call_id


def test_tool_call_completed_event():
    event = ToolCallCompletedEvent(
        call_id="call_1",
        tool_name="search",
        result={"items": 3},
        duration=0.5,
    )

    assert event.event_type == "tool.completed"
    assert event.data["duration"] == 0.5
    assert event.data["result"]["items"] == 3


def test_tool_call_failed_event():
    event = ToolCallFailedEvent(
        call_id="call_1",
        tool_name="search",
        error="Connection failed",
        error_type="ConnectionError",
        duration=0.2,
    )

    assert event.event_type == "tool.failed"
    assert event.data["error_type"] == "ConnectionError"


def test_llm_call_started_event():
    event = LLMCallStartedEvent(
        model="gpt-example",
        provider="example",
        prompt="Explain Python.",
    )

    assert event.event_type == "llm.started"
    assert event.data["model"] == "gpt-example"
    assert event.call_id


def test_llm_call_completed_event():
    event = LLMCallCompletedEvent(
        call_id="llm_1",
        model="gpt-example",
        provider="example",
        response="Python is a programming language.",
        duration=1.2,
        prompt_tokens=20,
        completion_tokens=30,
        total_tokens=50,
    )

    assert event.event_type == "llm.completed"
    assert event.data["total_tokens"] == 50
    assert event.data["duration"] == 1.2


def test_llm_call_failed_event():
    event = LLMCallFailedEvent(
        call_id="llm_1",
        model="gpt-example",
        error="Rate limit exceeded",
        error_type="RateLimitError",
        duration=0.3,
    )

    assert event.event_type == "llm.failed"
    assert event.data["error_type"] == "RateLimitError"

from agenttest.tracing.trace import Trace


def test_trace_filters_events_by_type():
    trace = Trace(agent_name="research_agent")

    trace.add_event(
        ToolCallStartedEvent(tool_name="search")
    )
    trace.add_event(
        LLMCallStartedEvent(model="example-model")
    )

    assert len(trace.get_events("tool.started")) == 1
    assert len(trace.get_events("llm.started")) == 1
    assert len(trace.get_events()) == 2


def test_trace_returns_tool_events():
    trace = Trace(agent_name="research_agent")

    trace.add_event(
        ToolCallStartedEvent(tool_name="search")
    )
    trace.add_event(
        LLMCallStartedEvent(model="example-model")
    )

    assert len(trace.tool_events) == 1
    assert trace.tool_events[0].tool_name == "search"


def test_trace_returns_llm_events():
    trace = Trace(agent_name="research_agent")

    trace.add_event(
        LLMCallStartedEvent(model="example-model")
    )
    trace.add_event(
        ToolCallStartedEvent(tool_name="search")
    )

    assert len(trace.llm_events) == 1
    assert trace.llm_events[0].model == "example-model"


def test_trace_counts_calls():
    trace = Trace(agent_name="research_agent")

    trace.add_event(
        ToolCallStartedEvent(tool_name="search")
    )
    trace.add_event(
        ToolCallStartedEvent(tool_name="calculator")
    )
    trace.add_event(
        LLMCallStartedEvent(model="example-model")
    )

    assert trace.tool_call_count == 2
    assert trace.llm_call_count == 1


def test_trace_groups_events_by_call_id():
    trace = Trace(agent_name="research_agent")

    started = ToolCallStartedEvent(tool_name="search")

    completed = ToolCallCompletedEvent(
        call_id=started.call_id,
        tool_name="search",
        result={"items": 3},
        duration=0.5,
    )

    trace.add_event(started)
    trace.add_event(completed)

    call_events = trace.get_call_events(started.call_id)

    assert len(call_events) == 2
    assert call_events[0].event_type == "tool.started"
    assert call_events[1].event_type == "tool.completed"


from agenttest.tracing.recorder import TraceRecorder
from agenttest.tracing.trace import Trace


def test_recorder_tracks_tool_success():
    trace = Trace(agent_name="research_agent")
    recorder = TraceRecorder(trace)

    call_id = recorder.tool_started(
        tool_name="search",
        arguments={"query": "AI agents"},
    )

    recorder.tool_completed(
        call_id=call_id,
        tool_name="search",
        result={"results": 3},
        duration=0.5,
    )

    events = trace.get_call_events(call_id)

    assert len(events) == 2
    assert events[0].event_type == "tool.started"
    assert events[1].event_type == "tool.completed"


def test_recorder_tracks_tool_failure():
    trace = Trace(agent_name="research_agent")
    recorder = TraceRecorder(trace)

    call_id = recorder.tool_started("search")

    recorder.tool_failed(
        call_id=call_id,
        tool_name="search",
        error=RuntimeError("Search unavailable"),
        duration=0.2,
    )

    events = trace.get_call_events(call_id)

    assert len(events) == 2
    assert events[1].event_type == "tool.failed"
    assert events[1].error_type == "RuntimeError"


def test_recorder_tracks_llm_success():
    trace = Trace(agent_name="research_agent")
    recorder = TraceRecorder(trace)

    call_id = recorder.llm_started(
        model="example-model",
        provider="example-provider",
        prompt="Explain RAG.",
    )

    recorder.llm_completed(
        call_id=call_id,
        model="example-model",
        response="RAG combines retrieval and generation.",
        duration=1.2,
        prompt_tokens=100,
        completion_tokens=30,
        total_tokens=130,
    )

    events = trace.get_call_events(call_id)

    assert len(events) == 2
    assert events[0].event_type == "llm.started"
    assert events[1].event_type == "llm.completed"
    assert events[1].total_tokens == 130


def test_recorder_tracks_llm_failure():
    trace = Trace(agent_name="research_agent")
    recorder = TraceRecorder(trace)

    call_id = recorder.llm_started(model="example-model")

    recorder.llm_failed(
        call_id=call_id,
        model="example-model",
        error=RuntimeError("API unavailable"),
        duration=0.3,
    )

    events = trace.get_call_events(call_id)

    assert len(events) == 2
    assert events[1].event_type == "llm.failed"
    assert events[1].error_type == "RuntimeError"


import json

from agenttest.tracing.trace import Trace
from agenttest.tracing.events import (
    ToolCallStartedEvent,
    ToolCallCompletedEvent,
    LLMCallCompletedEvent,
)


def test_trace_exports_as_dictionary():
    trace = Trace(agent_name="research_agent")
    trace.add_event(
        ToolCallStartedEvent(
            tool_name="search",
            arguments={"query": "Python"},
        )
    )

    data = trace.to_dict()

    assert isinstance(data, dict)
    assert data["agent_name"] == "research_agent"
    assert data["events"][0]["event_type"] == "tool.started"
    assert data["events"][0]["data"]["tool_name"] == "search"


def test_trace_exports_as_json():
    trace = Trace(agent_name="research_agent")
    trace.add_event(
        LLMCallCompletedEvent(
            call_id="llm-1",
            model="example-model",
            duration=1.2,
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150,
        )
    )

    exported = trace.to_json()
    data = json.loads(exported)

    assert data["agent_name"] == "research_agent"
    assert data["events"][0]["event_type"] == "llm.completed"
    assert data["events"][0]["data"]["total_tokens"] == 150


def test_trace_json_preserves_multiple_events():
    trace = Trace(agent_name="research_agent")

    started = ToolCallStartedEvent(tool_name="search")
    completed = ToolCallCompletedEvent(
        call_id=started.call_id,
        tool_name="search",
        result={"items": 3},
        duration=0.5,
    )

    trace.add_event(started)
    trace.add_event(completed)

    data = json.loads(trace.to_json())

    assert len(data["events"]) == 2
    assert data["events"][0]["event_type"] == "tool.started"
    assert data["events"][1]["event_type"] == "tool.completed"


import json

from agenttest.tracing.collector import TraceCollector
from agenttest.tracing.events import ToolCallStartedEvent


def test_collector_exports_all_traces():
    collector = TraceCollector()

    first = collector.start_trace("agent_one")
    first.add_event(
        ToolCallStartedEvent(tool_name="search")
    )

    second = collector.start_trace("agent_two")
    second.add_event(
        ToolCallStartedEvent(tool_name="calculator")
    )

    data = collector.to_dict()

    assert data["total_traces"] == 2
    assert len(data["traces"]) == 2
    assert data["traces"][0]["agent_name"] == "agent_one"
    assert data["traces"][1]["agent_name"] == "agent_two"


def test_collector_exports_json():
    collector = TraceCollector()
    collector.start_trace("research_agent")

    data = json.loads(collector.to_json())

    assert data["total_traces"] == 1
    assert data["traces"][0]["agent_name"] == "research_agent"


def test_empty_collector_exports_correctly():
    collector = TraceCollector()

    data = collector.to_dict()

    assert data == {
        "total_traces": 0,
        "traces": [],
    }
