<div align="center">

# 🧪 AgentTest

### A Python framework for testing, tracing, and evaluating AI agents.

Test your agents, validate their outputs, trace execution, and understand failures, in a way that is easier, more systematic, and framework-independent.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](#tech-stack)
[![Assertions: 15](https://img.shields.io/badge/assertions-15-purple.svg)](#6-assertion-system)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC.svg)](#running-tests)
[![Status: Under Development](https://img.shields.io/badge/status-under%20development-orange.svg)](#current-status)

[Why AgentTest?](#why-agenttest) · [Features](#current-features) · [Installation](#installation) · [Quick Start](#quick-start) · [Roadmap](#roadmap) · [Status](#current-status)

</div>

---

> [!WARNING]
> **🚧 AgentTest is under active development.**
> It is not yet production-ready. APIs may change without notice, features may be incomplete, and it is not published on PyPI. Use it for experimentation and feedback, and expect breaking changes between updates.

## Overview

AgentTest is a Python library that helps developers **test their AI agents, validate their outputs, trace execution, and understand failures**.

Register your existing agent, run it through a unified executor, record a trace of what happened, and verify the result with reusable assertions and test suites, with no need to rewrite your agent.

```mermaid
flowchart LR
    A[Python Agent] --> B[Executor]
    B --> C[Execution Trace]
    C --> D[Trace Collector]
    D --> E[Statistics]
    B --> F[Test Runner]
    G[Assertions] --> F
    H[Test Suite] --> F
    F --> I[Structured Test Results]
```

## Table of Contents

- [Why AgentTest?](#why-agenttest)
- [Current Features](#current-features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Running Tests](#running-tests)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Roadmap](#roadmap)
- [Design Principles](#design-principles)
- [Current Status](#current-status)
- [License](#license)

## Why AgentTest?

AI agents are difficult to test because their outputs and execution behavior can vary. Traditional unit testing does not always provide enough visibility into what an agent actually did.

AgentTest aims to answer four important questions:

| Question | What AgentTest provides |
|---|---|
| **Is my agent working correctly?** | Test cases, assertions, and test suites |
| **Are its responses meeting expectations?** | A rich set of output validators |
| **Why did my agent fail?** | Execution traces with events, timestamps, and error details |
| **How can I improve its behavior?** | Statistics today, automatic analysis planned |

## Current Features

### 1. Agent Registration

Register an existing Python callable as an AgentTest agent.

```python
from agenttest import Agent

def my_agent(prompt: str) -> str:
    return f"Response: {prompt}"

agent = Agent.from_callable(
    runner=my_agent,
    name="my_agent",
)
```

### 2. Agent Execution

Execute registered agents through the AgentTest executor.

- Synchronous execution
- Asynchronous execution
- Execution duration tracking
- Success and failure handling
- Error information capture

### 3. Execution Tracing

AgentTest records observable events during agent execution.

- Unique trace IDs
- Agent execution events
- Execution timestamps
- Execution duration
- Success and failure status
- Error messages and error types
- Trace collection and filtering
- Aggregated execution statistics

### 4. Configurable Input and Output Capture

Configure whether agent inputs and outputs should be included in traces.

```python
from agenttest import AgentTestConfig

config = AgentTestConfig(
    capture_input=True,
    capture_output=True,
)
```

Configuration objects are **immutable** after creation.

### 5. Agent Testing

Define individual test cases with expected outputs.

```python
from agenttest import TestCase

test_case = TestCase(
    name="greeting_test",
    input="Hello",
    expected_output="Response: Hello",
)
```

### 6. Assertion System

AgentTest currently provides **15 assertion types**.

| Category | Assertion | Purpose |
|---|---|---|
| **Text** | `EqualsAssertion` | Checks equality |
| | `ContainsAssertion` | Checks whether output contains a value |
| | `NotContainsAssertion` | Checks whether output excludes a value |
| | `RegexAssertion` | Validates regular-expression patterns |
| **Structure** | `JSONAssertion` | Validates JSON output |
| | `PydanticModelAssertion` | Validates output against a Pydantic model |
| | `TypeAssertion` | Checks output types |
| **Numeric** | `NumericAssertion` | Checks numeric ranges |
| | `ApproximateAssertion` | Checks approximate numeric equality |
| | `GreaterThanAssertion` | Checks whether a number exceeds a value |
| | `LessThanAssertion` | Checks whether a number is below a value |
| **Size** | `LengthAssertion` | Checks output length |
| | `EmptyAssertion` | Checks whether output is empty |
| | `NotEmptyAssertion` | Checks whether output is non-empty |
| **Custom** | `CustomAssertion` | Allows user-defined validation logic |

Custom assertions also handle exceptions raised by user-provided checks and report them as failed assertions.

### 7. Test Runner

The `TestRunner` executes test cases against registered agents. It provides:

- Test execution
- Assertion evaluation
- Structured test results
- Execution error information
- Trace ID association
- Synchronous and asynchronous execution

### 8. Test Suites

Group multiple test cases into a single suite.

```python
from agenttest import Agent, TestCase, TestSuite

def my_agent(prompt: str) -> str:
    return prompt.upper()

agent = Agent.from_callable(my_agent)

cases = [
    TestCase(
        name="hello_test",
        input="hello",
        expected_output="HELLO",
    ),
    TestCase(
        name="python_test",
        input="python",
        expected_output="PYTHON",
    ),
]

suite = TestSuite(
    name="uppercase_suite",
    agent=agent,
    cases=cases,
)

results = suite.run()
```

Suite results provide:

- Total tests
- Passed tests
- Failed tests
- Pass rate
- Failure rate
- Successful and failed test results
- Individual result lookup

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

### Run an agent and inspect its result

```python
from agenttest import Agent, Executor

def my_agent(prompt: str) -> str:
    return f"Response: {prompt}"

agent = Agent.from_callable(runner=my_agent, name="my_agent")

executor = Executor()
result = executor.execute(agent, "Hello")

print(result.output)
print(result.success)
print(result.duration)
print(result.trace_id)
```

### Test it with assertions

```python
from agenttest import TestCase
from agenttest.testing.assertions import ContainsAssertion, NotContainsAssertion
from agenttest.testing.runner import TestRunner

test_case = TestCase(
    name="response_quality_test",
    input="Hello",
    assertions=[
        ContainsAssertion("Response:"),
        NotContainsAssertion("I don't know"),
    ],
)

runner = TestRunner()
result = runner.run(agent, test_case)

print("Test passed:", result.passed)

for assertion in result.assertion_results:
    print(assertion.passed, assertion.message)
```

## Configuration

Control whether agent inputs and outputs are captured in execution traces.

```python
from agenttest import AgentTestConfig, Executor

config = AgentTestConfig(
    capture_input=True,
    capture_output=False,
)

executor = Executor(config=config)
```

| Option | Default | Description |
|---|:---:|---|
| `capture_input` | `True` | Store agent inputs in execution traces |
| `capture_output` | `True` | Store agent outputs in execution traces |

> [!NOTE]
> Essential execution metadata, such as timestamps, event types, and execution status, is captured independently of these settings.

## Running Tests

Run the complete test suite:

```bash
pytest -v
```

## Project Structure

```text
agenttest/
├── src/
│   └── agenttest/
│       ├── __init__.py
│       ├── core/
│       │   ├── agent.py
│       │   ├── config.py
│       │   └── executor.py
│       ├── tracing/
│       │   ├── events.py
│       │   ├── trace.py
│       │   ├── collector.py
│       │   └── stats.py
│       ├── testing/
│       │   ├── assertions.py
│       │   ├── case.py
│       │   ├── runner.py
│       │   └── suite.py
│       └── analysis/
│           └── __init__.py
├── tests/
├── examples/
├── pyproject.toml
└── README.md
```

| Package | Responsibility |
|---|---|
| `core` | Agent registration, execution, and configuration |
| `tracing` | Events, traces, collection, and statistics |
| `testing` | Assertions, test cases, runner, and test suites |
| `analysis` | Reserved for future analysis capabilities |

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core language |
| Pydantic | Data models and configuration |
| pytest | Testing |
| pytest-asyncio | Asynchronous testing |

## Roadmap

AgentTest is actively evolving. Everything below is **planned**, not yet available.

<details open>
<summary><b>Advanced Testing</b></summary>

- [ ] Parameterized testing
- [ ] JSON path and schema validation
- [ ] Multi-turn conversation testing
- [ ] Scenario-based testing
- [ ] Setup and teardown
- [ ] Test tagging and filtering

</details>

<details open>
<summary><b>Evaluation Engine</b></summary>

- [ ] Deterministic evaluation
- [ ] LLM-as-a-judge
- [ ] Correctness evaluation
- [ ] Relevance and completeness
- [ ] Groundedness and coherence
- [ ] Custom evaluators

</details>

<details open>
<summary><b>Advanced Tracing</b></summary>

- [ ] Tool-call tracing
- [ ] LLM-call tracing
- [ ] Nested spans
- [ ] Agent trajectory analysis
- [ ] Token and model metadata

</details>

<details open>
<summary><b>Performance and Reliability</b></summary>

- [ ] Latency analysis
- [ ] Token and cost tracking
- [ ] Concurrency testing
- [ ] Retry and failure recovery testing
- [ ] Regression testing

</details>

<details open>
<summary><b>Security Testing</b></summary>

- [ ] Prompt injection testing
- [ ] Jailbreak testing
- [ ] Sensitive information leakage checks
- [ ] Tool permission testing
- [ ] Agent memory testing

</details>

<details open>
<summary><b>Automatic Analysis</b></summary>

- [ ] Failure analysis
- [ ] Performance analysis
- [ ] Behavior analysis
- [ ] Reliability analysis
- [ ] Actionable improvement recommendations

</details>

<details open>
<summary><b>Ecosystem</b></summary>

- [ ] LangChain integration
- [ ] LangGraph integration
- [ ] CrewAI integration
- [ ] AutoGen integration
- [ ] OpenAI Agents SDK integration
- [ ] CLI and reporting
- [ ] Pytest integration

</details>

## Design Principles

| Principle | Description |
|---|---|
| **Framework agnostic** | Work with existing Python agent callables. |
| **Developer friendly** | Simple APIs and understandable test results. |
| **Modular** | Testing, tracing, evaluation, and analysis remain separate components. |
| **Extensible** | Allow developers to introduce custom assertions and evaluators. |
| **Observable** | Analyze observable agent behavior rather than assuming access to hidden model reasoning. |

## Current Status

AgentTest is under active development.

The core execution, tracing, testing, assertion, and test-suite foundations are **implemented**. Advanced testing, evaluation, and automatic analysis capabilities are **planned**.

Contributions, ideas, and feedback are welcome. Since the project is evolving quickly, please open an issue to discuss larger changes before submitting a pull request.

## License

License information will be added before the first public release.