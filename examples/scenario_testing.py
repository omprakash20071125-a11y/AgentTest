
from agenttest import (
    Agent,
    ScenarioStep,
    ScenarioTestCase,
    ScenarioRunner,
)


def booking_agent(prompt, history=None):
    history = history or []

    if prompt == "Find tickets from Jaipur to Delhi":
        return "Found 3 available tickets."

    if prompt == "Select the cheapest ticket":
        return "Selected ticket: ₹1500."

    if prompt == "Confirm the booking":
        return "Booking confirmed successfully."

    return "I could not understand the request."


agent = Agent.from_callable(
    booking_agent,
    name="booking_agent",
)

scenario = ScenarioTestCase(
    name="complete_ticket_booking",
    description="Test the complete ticket booking workflow.",
    steps=[
        ScenarioStep(
            name="search_tickets",
            input="Find tickets from Jaipur to Delhi",
            expected_output="Found 3 available tickets.",
        ),
        ScenarioStep(
            name="select_ticket",
            input="Select the cheapest ticket",
            expected_output="Selected ticket: ₹1500.",
        ),
        ScenarioStep(
            name="confirm_booking",
            input="Confirm the booking",
            expected_output="Booking confirmed successfully.",
        ),
    ],
)

runner = ScenarioRunner()
result = runner.run(agent, scenario)

print(f"Scenario: {result.scenario_name}")
print(f"Total steps: {result.total}")
print(f"Passed: {result.passed}")
print(f"Failed: {result.failed}")
print(f"Skipped: {result.skipped}")
print(f"Pass rate: {result.pass_rate:.2f}%")
print(f"Success: {result.success}")

for step in result.results:
    print(f"\nStep: {step.step_name}")
    print(f"Passed: {step.passed}")
    print(f"Output: {step.actual_output}")
