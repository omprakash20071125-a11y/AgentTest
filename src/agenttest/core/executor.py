import inspect
import time
from dataclasses import dataclass
from typing import Any

from agenttest.core.agent import Agent
from agenttest.core.config import AgentTestConfig
from agenttest.tracing.collector import TraceCollector
from agenttest.tracing.events import TraceEvent


@dataclass
class ExecutionResult:
    """Stores the result of an agent execution."""

    output: Any
    duration: float
    success: bool
    error: str | None = None
    error_type: str | None = None
    trace_id: str | None = None


class Executor:
    """Executes agents and records their execution traces."""

    def __init__(
    self,
    collector: TraceCollector | None = None,
    config: AgentTestConfig | None = None
    ):
        self.collector = collector or TraceCollector()
        self.config = config or AgentTestConfig()

    def execute(self, agent: Agent, prompt: str) -> ExecutionResult:
        trace = self.collector.start_trace(agent.name)

        trace.add_event(
            TraceEvent(
                event_type="agent.started",
                data={
                    "agent_name": agent.name,
                    "input": prompt if self.config.capture_input else None
                }
            )
        )

        start_time = time.perf_counter()

        try:
            output = agent.runner(prompt)
            duration = time.perf_counter() - start_time

            trace.add_event(
                TraceEvent(
                    event_type="agent.completed",
                    data={
                        "duration": duration,
                        "output": output if self.config.capture_output else None
                    }
                )
            )

            return ExecutionResult(
                output=output,
                duration=duration,
                success=True,
                trace_id=trace.trace_id
            )

        except Exception as exc:  # noqa: BLE001
            duration = time.perf_counter() - start_time

            trace.add_event(
                TraceEvent(
                    event_type="agent.failed",
                    data={
                        "duration": duration,
                        "error": str(exc),
                        "error_type": type(exc).__name__
                    }
                )
            )

            return ExecutionResult(
                output=None,
                duration=duration,
                success=False,
                error=str(exc),
                error_type=type(exc).__name__,
                trace_id=trace.trace_id
            )

    async def execute_async(
        self,
        agent: Agent,
        prompt: str
    ) -> ExecutionResult:

        trace = self.collector.start_trace(agent.name)

        trace.add_event(
            TraceEvent(
                event_type="agent.started",
                data={
                    "agent_name": agent.name,
                    "input": prompt if self.config.capture_input else None
                }
            )
        )

        start_time = time.perf_counter()

        try:
            output = agent.runner(prompt)

            if inspect.isawaitable(output):
                output = await output

            duration = time.perf_counter() - start_time

            trace.add_event(
                TraceEvent(
                    event_type="agent.completed",
                    data={
                        "duration": duration,
                        "output": output if self.config.capture_output else None
                    }
                )
            )

            return ExecutionResult(
                output=output,
                duration=duration,
                success=True,
                trace_id=trace.trace_id
            )

        except Exception as exc:  # noqa: BLE001
            duration = time.perf_counter() - start_time

            trace.add_event(
                TraceEvent(
                    event_type="agent.failed",
                    data={
                        "duration": duration,
                        "error": str(exc),
                        "error_type": type(exc).__name__
                    }
                )
            )

            return ExecutionResult(
                output=None,
                duration=duration,
                success=False,
                error=str(exc),
                error_type=type(exc).__name__,
                trace_id=trace.trace_id
            )
    
    def execute_with_history(
        self,
        agent: Agent,
        prompt: str,
        history: list[dict[str, str]],
    ) -> ExecutionResult:
        """Execute a conversational agent with previous conversation history."""

        trace = self.collector.start_trace(agent.name)

        trace.add_event(
            TraceEvent(
                event_type="agent.started",
                data={
                    "agent_name": agent.name,
                    "input": {
                        "prompt": prompt,
                        "history": history,
                    } if self.config.capture_input else None,
                },
            )
        )

        start_time = time.perf_counter()

        try:
            output = agent.runner(prompt, history=history)
            duration = time.perf_counter() - start_time

            trace.add_event(
                TraceEvent(
                    event_type="agent.completed",
                    data={
                        "duration": duration,
                        "output": output if self.config.capture_output else None,
                    },
                )
            )

            return ExecutionResult(
                output=output,
                duration=duration,
                success=True,
                trace_id=trace.trace_id,
            )

        except Exception as exc:  # noqa: BLE001
            duration = time.perf_counter() - start_time

            trace.add_event(
                TraceEvent(
                    event_type="agent.failed",
                    data={
                        "duration": duration,
                        "error": str(exc),
                        "error_type": type(exc).__name__,
                    },
                )
            )

            return ExecutionResult(
                output=None,
                duration=duration,
                success=False,
                error=str(exc),
                error_type=type(exc).__name__,
                trace_id=trace.trace_id,
            )

    async def execute_with_history_async(
        self,
        agent: Agent,
        prompt: str,
        history: list[dict[str, str]],
    ) -> ExecutionResult:
        """Asynchronously execute a conversational agent with history."""

        trace = self.collector.start_trace(agent.name)

        trace.add_event(
            TraceEvent(
                event_type="agent.started",
                data={
                    "agent_name": agent.name,
                    "input": {
                        "prompt": prompt,
                        "history": history,
                    } if self.config.capture_input else None,
                },
            )
        )

        start_time = time.perf_counter()

        try:
            output = agent.runner(prompt, history=history)

            if inspect.isawaitable(output):
                output = await output

            duration = time.perf_counter() - start_time

            trace.add_event(
                TraceEvent(
                    event_type="agent.completed",
                    data={
                        "duration": duration,
                        "output": output if self.config.capture_output else None,
                    },
                )
            )

            return ExecutionResult(
                output=output,
                duration=duration,
                success=True,
                trace_id=trace.trace_id,
            )

        except Exception as exc:  # noqa: BLE001
            duration = time.perf_counter() - start_time

            trace.add_event(
                TraceEvent(
                    event_type="agent.failed",
                    data={
                        "duration": duration,
                        "error": str(exc),
                        "error_type": type(exc).__name__,
                    },
                )
            )

            return ExecutionResult(
                output=None,
                duration=duration,
                success=False,
                error=str(exc),
                error_type=type(exc).__name__,
                trace_id=trace.trace_id,
            )
