
import pytest
from pydantic import ValidationError

from agenttest.testing.scenario import (
    ScenarioStep,
    ScenarioTestCase,
)


def test_scenario_step_creation():
    step = ScenarioStep(
        name="search",
        input="Search tickets",
    )

    assert step.name == "search"
    assert step.input == "Search tickets"
    assert step.expected_output is None
    assert step.assertions == []


def test_scenario_creation():
    scenario = ScenarioTestCase(
        name="ticket_booking",
        steps=[
            ScenarioStep(name="search", input="Search tickets"),
            ScenarioStep(name="book", input="Book ticket"),
        ],
    )

    assert scenario.name == "ticket_booking"
    assert len(scenario.steps) == 2
    assert scenario.stop_on_failure is True


def test_scenario_rejects_empty_steps():
    with pytest.raises(ValidationError):
        ScenarioTestCase(
            name="empty",
            steps=[],
        )


def test_scenario_rejects_duplicate_step_names():
    with pytest.raises(ValidationError):
        ScenarioTestCase(
            name="duplicate",
            steps=[
                ScenarioStep(name="search", input="Search"),
                ScenarioStep(name="search", input="Search again"),
            ],
        )


def test_scenario_rejects_empty_name():
    with pytest.raises(ValidationError):
        ScenarioTestCase(
            name="",
            steps=[
                ScenarioStep(name="search", input="Search"),
            ],
        )


def test_scenario_step_rejects_empty_input():
    with pytest.raises(ValidationError):
        ScenarioStep(
            name="search",
            input="",
        )


def test_scenario_can_continue_after_failure():
    scenario = ScenarioTestCase(
        name="continue_workflow",
        steps=[
            ScenarioStep(name="first", input="First"),
            ScenarioStep(name="second", input="Second"),
        ],
        stop_on_failure=False,
    )

    assert scenario.stop_on_failure is False


from agenttest.core.agent import Agent
from agenttest.testing.scenario import ScenarioRunner


def test_scenario_runner_executes_all_steps():
    execution_order = []

    def agent_runner(prompt, history=None):
        execution_order.append(prompt)
        return f"completed:{prompt}"

    agent = Agent.from_callable(agent_runner)

    scenario = ScenarioTestCase(
        name="booking",
        steps=[
            ScenarioStep(
                name="search",
                input="Search tickets",
                expected_output="completed:Search tickets",
            ),
            ScenarioStep(
                name="book",
                input="Book ticket",
                expected_output="completed:Book ticket",
            ),
        ],
    )

    result = ScenarioRunner().run(agent, scenario)

    assert execution_order == ["Search tickets", "Book ticket"]
    assert result.total == 2
    assert result.passed == 2
    assert result.failed == 0
    assert result.skipped == 0
    assert result.success is True


def test_scenario_runner_preserves_history():
    received_histories = []

    def agent_runner(prompt, history=None):
        received_histories.append(list(history or []))
        return f"response:{prompt}"

    agent = Agent.from_callable(agent_runner)

    scenario = ScenarioTestCase(
        name="history_test",
        steps=[
            ScenarioStep(name="first", input="Hello"),
            ScenarioStep(name="second", input="How are you?"),
        ],
    )

    ScenarioRunner().run(agent, scenario)

    assert received_histories[0] == []
    assert received_histories[1] == [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "response:Hello"},
    ]


def test_scenario_stops_after_failed_step():
    execution_order = []

    def agent_runner(prompt, history=None):
        execution_order.append(prompt)

        if prompt == "first":
            raise RuntimeError("Something failed")

        return prompt

    agent = Agent.from_callable(agent_runner)

    scenario = ScenarioTestCase(
        name="failure_test",
        steps=[
            ScenarioStep(name="first", input="first"),
            ScenarioStep(name="second", input="second"),
            ScenarioStep(name="third", input="third"),
        ],
    )

    result = ScenarioRunner().run(agent, scenario)

    assert execution_order == ["first"]
    assert result.failed == 1
    assert result.skipped == 2
    assert result.get_step_result("second").skipped is True
    assert result.get_step_result("third").skipped is True
    assert result.success is False


def test_scenario_continues_after_failed_step():
    execution_order = []

    def agent_runner(prompt, history=None):
        execution_order.append(prompt)

        if prompt == "first":
            raise RuntimeError("First step failed")

        return prompt

    agent = Agent.from_callable(agent_runner)

    scenario = ScenarioTestCase(
        name="continue_test",
        steps=[
            ScenarioStep(name="first", input="first"),
            ScenarioStep(
                name="second",
                input="second",
                expected_output="second",
            ),
        ],
        stop_on_failure=False,
    )

    result = ScenarioRunner().run(agent, scenario)

    assert execution_order == ["first", "second"]
    assert result.failed == 1
    assert result.passed == 1
    assert result.skipped == 0


def test_scenario_stops_after_assertion_failure():
    execution_order = []

    def agent_runner(prompt, history=None):
        execution_order.append(prompt)
        return "unexpected"

    agent = Agent.from_callable(agent_runner)

    scenario = ScenarioTestCase(
        name="assertion_failure",
        steps=[
            ScenarioStep(
                name="first",
                input="first",
                expected_output="expected",
            ),
            ScenarioStep(name="second", input="second"),
        ],
    )

    result = ScenarioRunner().run(agent, scenario)

    assert execution_order == ["first"]
    assert result.failed == 1
    assert result.skipped == 1


@pytest.mark.asyncio
async def test_async_scenario_runner():
    execution_order = []

    async def agent_runner(prompt, history=None):
        execution_order.append(prompt)
        return f"completed:{prompt}"

    agent = Agent.from_callable(agent_runner)

    scenario = ScenarioTestCase(
        name="async_booking",
        steps=[
            ScenarioStep(
                name="search",
                input="Search",
                expected_output="completed:Search",
            ),
            ScenarioStep(
                name="book",
                input="Book",
                expected_output="completed:Book",
            ),
        ],
    )

    result = await ScenarioRunner().run_async(agent, scenario)

    assert execution_order == ["Search", "Book"]
    assert result.passed == 2
    assert result.success is True


@pytest.mark.asyncio
async def test_async_scenario_failure_propagation():
    execution_order = []

    async def agent_runner(prompt, history=None):
        execution_order.append(prompt)

        if prompt == "first":
            raise RuntimeError("Async failure")

        return prompt

    agent = Agent.from_callable(agent_runner)

    scenario = ScenarioTestCase(
        name="async_failure",
        steps=[
            ScenarioStep(name="first", input="first"),
            ScenarioStep(name="second", input="second"),
        ],
    )

    result = await ScenarioRunner().run_async(agent, scenario)

    assert execution_order == ["first"]
    assert result.failed == 1
    assert result.skipped == 1
    assert result.success is False
