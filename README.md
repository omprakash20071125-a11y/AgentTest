<div align="center">

# 🧪 AgentTest

### A Python testing and evaluation framework for AI agents.

Execute agents, validate their outputs with assertions, test multi-turn conversations, and inspect execution traces, in a structured, framework-independent way.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](#tech-stack)
[![Assertions: 19](https://img.shields.io/badge/assertions-19-purple.svg)](#supported-assertions)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC.svg)](#development)
[![Status: Pre-release](https://img.shields.io/badge/status-pre--release-orange.svg)](#project-status)

[Features](#features) · [Installation](#installation) · [Quick Start](#quick-start) · [Assertions](#supported-assertions) · [Conversation Testing](#conversation-testing) · [Roadmap](#roadmap)

</div>

---

> [!WARNING]
> **🚧 AgentTest is under active development (pre-release).**
> It is not yet production-ready. APIs may change without notice, features may be incomplete, and it is not published on PyPI. Use it for experimentation and feedback, and expect breaking changes between updates.

## Overview

AgentTest is a Python library that helps developers **test, validate, trace, and analyze AI agents**.

It provides a structured way to execute agents, validate their outputs using assertions, test multi-turn conversations, and inspect execution traces. The long-term goal is a complete testing framework combined with an automatic analysis engine for AI agents.

```mermaid
flowchart LR
    A[Python Agent] --> B[Executor]
    B --> C[Execution Trace]
    C --> D[Trace Collector]
    D --> E[Statistics]
    B --> F[Test Runner]
    G[Assertions] --> F
    H[Test Suite] --> F
    I[Conversation Runner] --> B
    F --> J[Structured Test Results]
    I --> J
```

## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Supported Assertions](#supported-assertions)
- [Test Suites](#test-suites)
- [Parameterized Testing](#parameterized-testing)
- [Conversation Testing](#conversation-testing)
- [Tracing and Execution Statistics](#tracing-and-execution-statistics)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Development](#development)
- [Tech Stack](#tech-stack)
- [Roadmap](#roadmap)
- [Project Status](#project-status)
- [Contributing](#contributing)
- [License](#license)

## Features

### Implemented

| Feature | Description |
|---|---|
| **Agent Registration** | Register Python callables as agents |
| **Agent Execution** | Execute synchronous and asynchronous agents |
| **Execution Tracking** | Capture execution duration, success status, and errors |
| **Execution Tracing** | Record structured events for agent executions |
| **Trace Collection** | Store, retrieve, and filter execution traces |
| **Trace Statistics** | Calculate execution counts, success rates, and average duration |
| **Test Cases** | Define test inputs and expected outputs |
| **Assertions** | Validate outputs using built-in and custom assertions |
| **Parameterized Testing** | Generate multiple test cases from input/output pairs |
| **Test Suites** | Group and execute multiple test cases against an agent |
| **Conversation Testing** | Test multi-turn interactions while preserving conversation history |
| **Async Testing** | Support asynchronous agent execution and conversation testing |

### Planned

LLM-based evaluation · Advanced agent observability · Tool and LLM call tracking · Performance and reliability testing · Security and memory testing · Automatic analysis and recommendations · Regression testing · Agent framework integrations · CLI and reporting · Pytest integration

See the full [Roadmap](#roadmap).

## Installation

> [!NOTE]
> AgentTest is not yet published on PyPI, so install it from source.

**1. Clone the repository**

```bash
git clone https://github.com/omprakash20071125-a11y/AgentTest.git
cd AgentTest
```

**2. Create a virtual environment**

```bash
python -m venv .venv
```

**3. Activate it**

| Platform | Command |
|---|---|
| macOS / Linux | `source .venv/bin/activate` |
| Windows | `.venv\Scripts\activate` |

**4. Install in development mode**

```bash
pip install -e ".[dev]"
```

## Quick Start

### 1. Register an agent

```python
from agenttest.core.agent import Agent

def my_agent(prompt: str) -> str:
    return f"You asked: {prompt}"

agent = Agent.from_callable(
    runner=my_agent,
    name="my_agent",
)
```

### 2. Execute the agent

```python
from agenttest.core.executor import Executor

executor = Executor()

result = executor.execute(
    agent=agent,
    prompt="Hello, how are you?",
)

print(result.output)
print(result.success)
print(result.duration)
print(result.trace_id)
```

### 3. Create a test case

```python
from agenttest.testing.case import TestCase
from agenttest.testing.assertions import EqualsAssertion

test_case = TestCase(
    name="greeting_test",
    input="Hello",
    expected_output="You asked: Hello",
    assertions=[
        EqualsAssertion(expected="You asked: Hello"),
    ],
)
```

### 4. Run the test

```python
from agenttest.testing.runner import TestRunner

runner = TestRunner()

result = runner.run(
    agent=agent,
    test_case=test_case,
)

print(result.passed)
print(result.actual_output)
```

## Supported Assertions

AgentTest currently provides **19 assertion types**.

| Category | Assertion | Description |
|---|---|---|
| **Text** | `EqualsAssertion` | Checks exact equality |
| | `ContainsAssertion` | Checks whether output contains a value |
| | `NotContainsAssertion` | Checks whether output excludes a value |
| | `RegexAssertion` | Validates output using a regular expression |
| **Structure** | `JSONAssertion` | Checks whether output is valid JSON |
| | `JSONPathAssertion` | Extracts and validates JSON values using JSONPath |
| | `PydanticModelAssertion` | Validates output against a Pydantic model |
| | `TypeAssertion` | Validates output type |
| **Numeric** | `NumericAssertion` | Checks numeric ranges |
| | `ApproximateAssertion` | Checks approximate numeric equality |
| | `GreaterThanAssertion` | Checks whether output is greater than a value |
| | `LessThanAssertion` | Checks whether output is less than a value |
| **Size** | `LengthAssertion` | Validates output length |
| | `EmptyAssertion` | Checks whether output is empty |
| | `NotEmptyAssertion` | Checks whether output is not empty |
| **Composite** | `AllOfAssertion` | Requires all child assertions to pass |
| | `AnyOfAssertion` | Requires at least one child assertion to pass |
| | `NotAssertion` | Negates another assertion |
| **Custom** | `CustomAssertion` | Allows custom validation logic |

**Example: combining assertions**

```python
from agenttest.testing.assertions import (
    AllOfAssertion,
    ContainsAssertion,
    LengthAssertion,
)

assertion = AllOfAssertion(
    assertions=[
        ContainsAssertion(expected="Python"),
        LengthAssertion(minimum=10),
    ]
)

result = assertion.evaluate("I enjoy programming in Python.")

print(result.passed)
print(result.message)
```

Every assertion returns a structured `AssertionResult` containing:

| Field | Description |
|---|---|
| `passed` | Whether the assertion passed |
| `expected` | The expected value |
| `actual` | The actual value |
| `message` | A human-readable explanation |

## Test Suites

Group multiple test cases and execute them against one agent.

```python
from agenttest.testing.case import TestCase
from agenttest.testing.suite import TestSuite

cases = [
    TestCase(
        name="greeting",
        input="Hello",
        expected_output="You asked: Hello",
    ),
    TestCase(
        name="question",
        input="How are you?",
        expected_output="You asked: How are you?",
    ),
]

suite = TestSuite(
    name="basic_agent_tests",
    agent=agent,
    test_cases=cases,
)

result = suite.run()

print("Total:", result.total)
print("Passed:", result.passed)
print("Failed:", result.failed)
print("Pass rate:", result.pass_rate)
```

Suite results provide aggregated information about test execution, including passed and failed results.

## Parameterized Testing

Generate multiple test cases without manually creating each one.

```python
from agenttest.testing.case import TestCase

cases = TestCase.parametrize(
    name="greeting",
    cases=[
        ("Hello", "You asked: Hello"),
        ("Hi", "You asked: Hi"),
        ("Good morning", "You asked: Good morning"),
    ],
)

print(len(cases))  # 3
```

This generates uniquely named test cases: `greeting_1`, `greeting_2`, and `greeting_3`.

## Conversation Testing

AgentTest supports **multi-turn conversation testing**. Conversation tests preserve previous user messages and agent responses so you can test behavior across multiple interactions.

### 1. Define a conversational agent

Conversational agents must accept the current prompt and the previous conversation through a `history` argument.

```python
def conversational_agent(prompt, history):
    if "What is my name?" in prompt:
        return "Your name is Rahul."

    return "Nice to meet you, Rahul!"

agent = Agent.from_callable(
    conversational_agent,
    name="memory_agent",
)
```

### 2. Create a conversation test

```python
from agenttest.testing.conversation import (
    ConversationTurn,
    ConversationTestCase,
    ConversationRunner,
)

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
```

### 3. Execute the conversation

```python
runner = ConversationRunner()

result = runner.run(
    agent=agent,
    conversation=conversation,
)

print(result.passed)
print(result.total_turns)
print(result.passed_turns)
print(result.failed_turns)
```

**Conversation testing currently supports:**

- Multiple conversation turns
- Conversation history preservation
- Custom assertions for individual turns
- Optional expected outputs
- Per-turn results
- Synchronous and asynchronous execution
- Stopping after an execution failure
- Continuing after an assertion failure

## Tracing and Execution Statistics

AgentTest records structured events during agent execution.

```python
from agenttest.core.executor import Executor

executor = Executor()

result = executor.execute(
    agent=agent,
    prompt="Hello",
)

collector = executor.collector

print("Total executions:", collector.total_traces)
print("Successful:", collector.success_count)
print("Failed:", collector.failure_count)
print("Success rate:", collector.success_rate)
print("Average duration:", collector.average_duration)
```

**Trace information includes:**

- Trace ID
- Agent name
- Execution events
- Execution status
- Execution duration
- Error information

The trace collector also supports retrieving traces by agent and filtering successful or failed executions.

## Configuration

Control whether agent inputs and outputs are recorded in execution traces.

```python
from agenttest.core.config import AgentTestConfig
from agenttest.core.executor import Executor

config = AgentTestConfig(
    capture_input=True,
    capture_output=True,
)

executor = Executor(config=config)
```

| Option | Default | Description |
|---|:---:|---|
| `capture_input` | `True` | Store agent inputs in execution traces |
| `capture_output` | `True` | Store agent outputs in execution traces |

> [!NOTE]
> Essential execution metadata, such as timestamps, event types, and execution status, is captured independently of these settings.

## Project Structure

```text
AgentTest/
├── src/
│   └── agenttest/
│       ├── __init__.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── agent.py
│       │   ├── executor.py
│       │   └── config.py
│       ├── tracing/
│       │   ├── __init__.py
│       │   ├── events.py
│       │   ├── trace.py
│       │   ├── collector.py
│       │   └── stats.py
│       ├── testing/
│       │   ├── __init__.py
│       │   ├── case.py
│       │   ├── runner.py
│       │   ├── assertions.py
│       │   ├── suite.py
│       │   └── conversation.py
│       └── analysis/
│           └── __init__.py
├── tests/
│   ├── test_agent.py
│   ├── test_executor.py
│   ├── test_tracing.py
│   ├── test_public_api.py
│   ├── test_testing.py
│   ├── test_suite.py
│   └── test_conversation.py
├── examples/
│   └── simple_agent.py
├── pyproject.toml
└── README.md
```

| Package | Responsibility |
|---|---|
| `core` | Agent registration, execution, and configuration |
| `tracing` | Events, traces, collection, and statistics |
| `testing` | Assertions, test cases, runner, suites, and conversation testing |
| `analysis` | Reserved for future analysis capabilities |

## Development

Install development dependencies:

```bash
pip install -e ".[dev]"
```

Run the complete test suite:

```bash
pytest -v
```

Run a specific module's tests:

```bash
pytest tests/test_conversation.py -v
```

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core language |
| Pydantic | Data models and configuration |
| pytest | Testing |
| pytest-asyncio | Asynchronous testing |

## Roadmap

The following features are **planned** for future releases and are not yet available.

<details open>
<summary><b>1. Advanced Testing</b></summary>

- [ ] Setup and teardown hooks
- [ ] Fixtures
- [ ] Test tags and filtering
- [ ] Scenario testing
- [ ] Advanced validation

</details>

<details open>
<summary><b>2. Evaluation Engine</b></summary>

- [ ] Deterministic evaluators
- [ ] LLM-as-a-judge
- [ ] Correctness, relevance, and completeness
- [ ] Groundedness and coherence
- [ ] Custom evaluators

</details>

<details open>
<summary><b>3. Advanced Tracing</b></summary>

- [ ] LLM call tracking
- [ ] Tool call tracking
- [ ] Nested spans
- [ ] Token and model metadata
- [ ] Trajectory inspection

</details>

<details open>
<summary><b>4. Performance and Reliability</b></summary>

- [ ] Latency percentiles
- [ ] Token and cost tracking
- [ ] Concurrent execution testing
- [ ] Timeout and retry testing
- [ ] Stability and robustness testing

</details>

<details open>
<summary><b>5. Security and Memory Testing</b></summary>

- [ ] Prompt injection testing
- [ ] Jailbreak testing
- [ ] Sensitive information leakage
- [ ] Tool permission testing
- [ ] Memory retrieval and consistency

</details>

<details open>
<summary><b>6. Automatic Analysis Engine</b></summary>

- [ ] Failure analysis
- [ ] Performance analysis
- [ ] Behavior analysis
- [ ] Reliability analysis
- [ ] Automatic recommendations

</details>

<details open>
<summary><b>7. Regression Testing</b></summary>

- [ ] Baseline management
- [ ] Version comparisons
- [ ] Regression detection

</details>

<details open>
<summary><b>8. Integrations</b></summary>

- [ ] LangChain
- [ ] LangGraph
- [ ] CrewAI
- [ ] AutoGen
- [ ] OpenAI Agents SDK
- [ ] PydanticAI
- [ ] Custom Python agents

</details>

<details open>
<summary><b>9. Developer Experience</b></summary>

- [ ] SQLite and persistent storage
- [ ] JSON, Markdown, and HTML reports
- [ ] CLI
- [ ] Pytest integration
- [ ] Documentation
- [ ] CI/CD support
- [ ] PyPI release

</details>

## Project Status

**Active Development: Pre-release**

AgentTest is being developed incrementally. Its core execution, tracing, and testing foundations are **implemented**. Advanced evaluation, automatic analysis, and framework integrations are still **under development**.

The first stable public release will be announced once the core functionality, documentation, and test suite are sufficiently mature.

## Contributing

Contributions, suggestions, and feedback are welcome.

The project is under active development, and its APIs may change before the first stable release. Please open an issue to discuss larger changes before submitting a pull request.

## License

To be specified before the first public release.