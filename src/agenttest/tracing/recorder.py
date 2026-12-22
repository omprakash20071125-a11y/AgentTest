
from typing import Any
from uuid import uuid4

from agenttest.tracing.events import (
    LLMCallCompletedEvent,
    LLMCallFailedEvent,
    LLMCallStartedEvent,
    ToolCallCompletedEvent,
    ToolCallFailedEvent,
    ToolCallStartedEvent,
)
from agenttest.tracing.trace import Trace


class TraceRecorder:
    """Provides a convenient API for recording agent tool and LLM activity."""

    def __init__(self, trace: Trace):
        self.trace = trace

    def tool_started(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
    ) -> str:
        call_id = str(uuid4())

        self.trace.add_event(
            ToolCallStartedEvent(
                call_id=call_id,
                tool_name=tool_name,
                arguments=arguments or {},
            )
        )

        return call_id

    def tool_completed(
        self,
        call_id: str,
        tool_name: str,
        result: Any = None,
        duration: float = 0.0,
    ) -> None:
        self.trace.add_event(
            ToolCallCompletedEvent(
                call_id=call_id,
                tool_name=tool_name,
                result=result,
                duration=duration,
            )
        )

    def tool_failed(
        self,
        call_id: str,
        tool_name: str,
        error: Exception,
        duration: float = 0.0,
    ) -> None:
        self.trace.add_event(
            ToolCallFailedEvent(
                call_id=call_id,
                tool_name=tool_name,
                error=str(error),
                error_type=type(error).__name__,
                duration=duration,
            )
        )

    def llm_started(
        self,
        model: str,
        provider: str | None = None,
        prompt: str | None = None,
    ) -> str:
        call_id = str(uuid4())

        self.trace.add_event(
            LLMCallStartedEvent(
                call_id=call_id,
                model=model,
                provider=provider,
                prompt=prompt,
            )
        )

        return call_id

    def llm_completed(
        self,
        call_id: str,
        model: str,
        response: Any = None,
        duration: float = 0.0,
        provider: str | None = None,
        prompt_tokens: int | None = None,
        completion_tokens: int | None = None,
        total_tokens: int | None = None,
    ) -> None:
        self.trace.add_event(
            LLMCallCompletedEvent(
                call_id=call_id,
                model=model,
                provider=provider,
                response=response,
                duration=duration,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
            )
        )

    def llm_failed(
        self,
        call_id: str,
        model: str,
        error: Exception,
        duration: float = 0.0,
        provider: str | None = None,
    ) -> None:
        self.trace.add_event(
            LLMCallFailedEvent(
                call_id=call_id,
                model=model,
                provider=provider,
                error=str(error),
                error_type=type(error).__name__,
                duration=duration,
            )
        )
