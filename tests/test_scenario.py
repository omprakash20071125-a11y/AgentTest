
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
