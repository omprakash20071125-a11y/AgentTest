from typing import Any
from pydantic import BaseModel, ConfigDict, Field, field_validator
from agenttest.testing.assertions import Assertion
from dataclasses import dataclass, field
from agenttest.core.agent import Agent
from agenttest.core.executor import Executor
from agenttest.testing.assertions import (
    Assertion,
    AssertionResult,
    EqualsAssertion,
)


class ConversationTurn(BaseModel):
    """Represents one user-agent interaction in a conversation."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    input: str
    expected_output: Any = None
    assertions: list[Assertion] = Field(default_factory=list)


class ConversationTestCase(BaseModel):
    """Represents a multi-turn conversation test case."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    __test__ = False

    name: str
    turns: list[ConversationTurn]
    description: str | None = None

    @field_validator("turns")
    @classmethod
    def validate_turns(cls, turns: list[ConversationTurn]):
        if not turns:
            raise ValueError("A conversation must contain at least one turn.")

        return turns

@dataclass
class ConversationTurnResult:
    """Stores the result of one conversation turn."""

    turn_index: int
    input: str
    actual_output: Any
    expected_output: Any
    passed: bool
    assertion_results: list[AssertionResult] = field(default_factory=list)
    execution_error: str | None = None
    trace_id: str | None = None


@dataclass
class ConversationResult:
    """Stores the result of a complete conversation test."""

    conversation_name: str
    turn_results: list[ConversationTurnResult] = field(default_factory=list)

    @property
    def total_turns(self) -> int:
        return len(self.turn_results)

    @property
    def passed_turns(self) -> int:
        return sum(result.passed for result in self.turn_results)

    @property
    def failed_turns(self) -> int:
        return self.total_turns - self.passed_turns

    @property
    def passed(self) -> bool:
        return self.total_turns > 0 and self.failed_turns == 0

class ConversationRunner:
    """Executes multi-turn conversation tests."""

    def __init__(self, executor: Executor | None = None):
        self.executor = executor or Executor()

    def _evaluate_turn(
        self,
        turn: ConversationTurn,
        turn_index: int,
        execution_result: Any,
    ) -> ConversationTurnResult:

        if not execution_result.success:
            return ConversationTurnResult(
                turn_index=turn_index,
                input=turn.input,
                actual_output=None,
                expected_output=turn.expected_output,
                passed=False,
                execution_error=execution_result.error,
                trace_id=execution_result.trace_id,
            )

        if turn.assertions:
            assertions = turn.assertions

        elif "expected_output" in turn.model_fields_set:
            assertions = [
                EqualsAssertion(expected=turn.expected_output)
            ]

        else:
            assertions = []

        assertion_results = [
            assertion.evaluate(execution_result.output)
            for assertion in assertions
                ]

        passed = all(result.passed for result in assertion_results)

        return ConversationTurnResult(
            turn_index=turn_index,
            input=turn.input,
            actual_output=execution_result.output,
            expected_output=turn.expected_output,
            passed=passed,
            assertion_results=assertion_results,
            trace_id=execution_result.trace_id,
        )

    def run(
        self,
        agent: Agent,
        conversation: ConversationTestCase,
    ) -> ConversationResult:

        history: list[dict[str, str]] = []
        result = ConversationResult(
            conversation_name=conversation.name
        )

        for index, turn in enumerate(conversation.turns, start=1):
            execution = self.executor.execute_with_history(
                agent=agent,
                prompt=turn.input,
                history=list(history),
            )

            turn_result = self._evaluate_turn(
                turn=turn,
                turn_index=index,
                execution_result=execution,
            )
            result.turn_results.append(turn_result)

            # Stop if execution failed because there is no response
            # to pass into the next turn.
            if not execution.success:
                break

            # Preserve the conversation for the next turn.
            history.append({
                "role": "user",
                "content": turn.input,
            })
            history.append({
                "role": "assistant",
                "content": str(execution.output),
            })

        return result

    async def run_async(
        self,
        agent: Agent,
        conversation: ConversationTestCase,
    ) -> ConversationResult:

        history: list[dict[str, str]] = []
        result = ConversationResult(
            conversation_name=conversation.name
        )

        for index, turn in enumerate(conversation.turns, start=1):
            execution = await self.executor.execute_with_history_async(
                agent=agent,
                prompt=turn.input,
                history=list(history),
            )

            turn_result = self._evaluate_turn(
                turn=turn,
                turn_index=index,
                execution_result=execution,
            )
            result.turn_results.append(turn_result)

            if not execution.success:
                break

            history.append({
                "role": "user",
                "content": turn.input,
            })
            history.append({
                "role": "assistant",
                "content": str(execution.output),
            })

        return result