
from agenttest import Agent, TestCase, TestRunner


# 1. Define a simple agent
def greeting_agent(prompt: str) -> str:
    return "Hello! How can I help you?"


agent = Agent.from_callable(
    greeting_agent,
    name="greeting-agent",
)


# 2. Define a test case
test_case = TestCase(
    name="greeting-test",
    input="Say hello",
    expected_output="Hello! How can I help you?",
)


# 3. Execute the test
runner = TestRunner()
result = runner.run(agent, test_case)


# 4. Display the result
print(f"Test name: {result.test_name}")
print(f"Passed: {result.passed}")
print(f"Actual output: {result.actual_output}")
print(f"Trace ID: {result.trace_id}")
