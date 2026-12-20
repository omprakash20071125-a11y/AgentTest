
import pytest

from agenttest.testing.conversation import (
    ConversationTurn,
    ConversationTestCase,
)
from agenttest.testing.assertions import ContainsAssertion


def test_conversation_turn_creation():
    turn = ConversationTurn(
        input="What is my name?",
        expected_output="Rahul",
        assertions=[ContainsAssertion("Rahul")],
    )

    assert turn.input == "What is my name?"
    assert turn.expected_output == "Rahul"
    assert len(turn.assertions) == 1


def test_conversation_test_case_creation():
    conversation = ConversationTestCase(
        name="memory_test",
        turns=[
            ConversationTurn(input="My name is Rahul."),
            ConversationTurn(
                input="What is my name?",
                expected_output="Rahul",
            ),
        ],
    )

    assert conversation.name == "memory_test"
    assert len(conversation.turns) == 2


def test_conversation_requires_at_least_one_turn():
    with pytest.raises(ValueError):
        ConversationTestCase(
            name="empty_conversation",
            turns=[],
        )


def test_conversation_turns_default_to_empty_assertions():
    turn = ConversationTurn(input="Hello")

    assert turn.assertions == []

import pytest

from agenttest.core.agent import Agent
from agenttest.testing.conversation import (
    ConversationTurn,
    ConversationTestCase,
    ConversationRunner,
)


def test_conversation_runner_preserves_history():
    def conversational_agent(prompt, history):
        if prompt == "My name is Rahul.":
            return "Nice to meet you, Rahul!"

        if prompt == "What is my name?":
            return "Your name is Rahul."

        return "I don't know."

    agent = Agent.from_callable(conversational_agent)

    conversation = ConversationTestCase(
        name="memory_test",
        turns=[
            ConversationTurn(
                input="My name is Rahul.",
                expected_output="Nice to meet you, Rahul!",
            ),
            ConversationTurn(
                input="What is my name?",
                expected_output="Your name is Rahul.",
            ),
        ],
    )

    runner = ConversationRunner()
    result = runner.run(agent, conversation)

    assert result.passed is True
    assert result.total_turns == 2
    assert result.passed_turns == 2
    assert result.failed_turns == 0


@pytest.mark.asyncio
async def test_conversation_runner_async():
    async def conversational_agent(prompt, history):
        if not history:
            return "Nice to meet you, Rahul!"

        return "Your name is Rahul."

    agent = Agent.from_callable(conversational_agent)

    conversation = ConversationTestCase(
        name="async_memory_test",
        turns=[
            ConversationTurn(
                input="My name is Rahul.",
                expected_output="Nice to meet you, Rahul!",
            ),
            ConversationTurn(
                input="What is my name?",
                expected_output="Your name is Rahul.",
            ),
        ],
    )

    runner = ConversationRunner()
    result = await runner.run_async(agent, conversation)

    assert result.passed is True
    assert result.total_turns == 2
    assert result.passed_turns == 2


def test_conversation_stops_after_execution_failure():
    def faulty_agent(prompt, history):
        if prompt == "First":
            return "First response"

        raise ValueError("Something went wrong")

    agent = Agent.from_callable(faulty_agent)

    conversation = ConversationTestCase(
        name="failure_test",
        turns=[
            ConversationTurn(
                input="First",
                expected_output="First response",
            ),
            ConversationTurn(
                input="Second",
                expected_output="Second response",
            ),
            ConversationTurn(
                input="Third",
                expected_output="Third response",
            ),
        ],
    )

    result = ConversationRunner().run(agent, conversation)

    assert result.passed is False
    assert result.total_turns == 2
    assert result.passed_turns == 1
    assert result.failed_turns == 1

import pytest

from agenttest.core.agent import Agent
from agenttest.testing.assertions import ContainsAssertion
from agenttest.testing.conversation import (
    ConversationTurn,
    ConversationTestCase,
    ConversationRunner,
)


def test_conversation_runner_preserves_history():
    def agent_runner(prompt, history):
        if prompt == "What is my name?":
            return "Your name is Rahul."

        return "Nice to meet you, Rahul!"

    agent = Agent.from_callable(agent_runner)
    conversation = ConversationTestCase(
        name="memory_test",
        turns=[
            ConversationTurn(
                input="My name is Rahul.",
                expected_output="Nice to meet you, Rahul!",
            ),
            ConversationTurn(
                input="What is my name?",
                expected_output="Your name is Rahul.",
            ),
        ],
    )

    result = ConversationRunner().run(agent, conversation)

    assert result.passed is True
    assert result.total_turns == 2
    assert result.passed_turns == 2
    assert result.failed_turns == 0


def test_conversation_runner_with_custom_assertion():
    def agent_runner(prompt, history):
        return "The answer is 42."

    agent = Agent.from_callable(agent_runner)

    conversation = ConversationTestCase(
        name="custom_assertion_test",
        turns=[
            ConversationTurn(
                input="What is the answer?",
                assertions=[
                    ContainsAssertion(expected="42")
                ],
            ),
        ],
    )

    result = ConversationRunner().run(agent, conversation)

    assert result.passed is True
    assert result.turn_results[0].assertion_results[0].passed is True


def test_conversation_runner_continues_after_assertion_failure():
    def agent_runner(prompt, history):
        return "Some response."

    agent = Agent.from_callable(agent_runner)

    conversation = ConversationTestCase(
        name="assertion_failure_test",
        turns=[
            ConversationTurn(
                input="First question",
                expected_output="Expected response",
            ),
            ConversationTurn(
                input="Second question",
                expected_output="Some response.",
            ),
        ],
    )

    result = ConversationRunner().run(agent, conversation)

    assert result.total_turns == 2
    assert result.failed_turns == 1
    assert result.passed_turns == 1
    assert result.passed is False


@pytest.mark.asyncio
async def test_conversation_runner_async():
    async def agent_runner(prompt, history):
        if prompt == "What is my name?":
            return "Your name is Rahul."

        return "Nice to meet you, Rahul!"

    agent = Agent.from_callable(agent_runner)

    conversation = ConversationTestCase(
        name="async_memory_test",
        turns=[
            ConversationTurn(
                input="My name is Rahul.",
                expected_output="Nice to meet you, Rahul!",
            ),
            ConversationTurn(
                input="What is my name?",
                expected_output="Your name is Rahul.",
            ),
        ],
    )

    result = await ConversationRunner().run_async(
        agent,
        conversation,
    )

    assert result.passed is True
    assert result.total_turns == 2
    assert result.passed_turns == 2

def test_conversation_without_expected_output():
    def agent_runner(prompt, history):
        return "Hello! How can I help?"

    agent = Agent.from_callable(agent_runner)

    conversation = ConversationTestCase(
        name="no_expected_output",
        turns=[
            ConversationTurn(input="Hello"),
        ],
    )

    result = ConversationRunner().run(agent, conversation)

    assert result.passed is True
    assert result.turn_results[0].actual_output == "Hello! How can I help?"
    assert result.turn_results[0].assertion_results == []


def test_conversation_with_explicit_none_expected_output():
    def agent_runner(prompt, history):
        return None

    agent = Agent.from_callable(agent_runner)

    conversation = ConversationTestCase(
        name="explicit_none",
        turns=[
            ConversationTurn(
                input="Return nothing",
                expected_output=None,
            ),
        ],
    )

    result = ConversationRunner().run(agent, conversation)

    assert result.passed is True
    assert len(result.turn_results[0].assertion_results) == 1