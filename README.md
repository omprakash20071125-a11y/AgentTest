<div align="center">

# 🧪 AgentTest

### A Python framework for testing, tracing, and analyzing AI agents.

Evaluate the reliability and behavior of AI agents through structured test cases, reusable assertions, test suites, execution tracing, and performance statistics.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](#tech-stack)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](#license)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC.svg)](#running-tests)
[![Status: Under Development](https://img.shields.io/badge/status-under%20development-orange.svg)](#roadmap)

[Features](#features) · [Installation](#installation) · [Quick Start](#quick-start) · [Configuration](#configuration) · [Project Structure](#project-structure) · [Roadmap](#roadmap)

</div>

---

> [!WARNING]
> **🚧 AgentTest is under active development.**
> It is not yet production-ready. APIs may change without notice, features may be incomplete, and it is not published on PyPI. Use it for experimentation and feedback, and expect breaking changes between updates.

## Overview

The goal of AgentTest is to make testing AI agents **as straightforward as testing regular Python applications**.

Register your existing agent, run it through a unified executor, record a trace of what happened, and verify the result with reusable assertions and test suites, with no need to rewrite your agent.

```mermaid
flowchart LR
    A[Python Agent] --> B[Executor]
    B --> C[Execution Trace]
    C --> D[Trace Collector]
    D --> E[Statistics]
    B --> F[Test Runner]
    G[Assertions] --> F
    F --> H[Structured Test Results]
    I[Test Suite] --> F
    H --> J[Pass / Fail Rates]
```

## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Running Tests](#running-tests)
- [Tech Stack](#tech-stack)
- [Roadmap](#roadmap)
- [Vision](#vision)
- [Contributing](#contributing)
- [License](#license)

## Features

### 1. Agent Registration

- Register any Python callable as an agent
- Support synchronous and asynchronous agents
- Give agents custom names
- No need to rewrite your existing agent implementation

### 2. Agent Execution

- Execute registered agents through a unified executor
- Support synchronous and asynchronous execution
- Capture execution duration
- Track success and failure
- Capture exception information
- Return structured execution results

### 3. Execution Tracing

- Generate a unique trace for every execution
- Record agent start, completion, and failure events
- Capture timestamps and execution metadata
- Optionally capture agent inputs and outputs
- Track error messages and exception types

### 4. Trace Collection and Statistics

- Store multiple execution traces
- Retrieve traces by ID or agent name
- Filter successful and failed executions
- Calculate total, successful, and failed execution counts
- Calculate success rate and average execution duration
- Generate aggregated trace statistics

### 5. Configurable Capture

- Choose whether agent inputs are captured in traces
- Choose whether agent outputs are captured in traces
- See [Configuration](#configuration) for details

### 6. Built-in Assertions

Create test cases for your agents and validate their outputs using assertions.

| Assertion | Description |
|---|---|
| `EqualsAssertion` | Checks exact equality |
| `ContainsAssertion` | Checks whether the output contains a value |
| `NotContainsAssertion` | Checks whether the output excludes a value |
| `RegexAssertion` | Validates output using regular expressions |
| `JSONAssertion` | Validates JSON output |
| `PydanticModelAssertion` | Validates output against a Pydantic model |
| `NumericAssertion` | Checks numeric ranges |
| `ApproximateAssertion` | Checks approximate numeric equality using a tolerance |

Each assertion returns an `AssertionResult` containing:

- Pass/fail status
- Expected value
- Actual value
- Human-readable explanation

### 7. Test Runner

- Execute individual test cases
- Evaluate configured assertions
- Support synchronous and asynchronous testing
- Return structured test results
- Associate test results with execution traces

### 8. Test Suites

- Group multiple test cases
- Execute complete test suites
- Support synchronous and asynchronous execution
- Calculate pass rates and failure rates
- Retrieve individual test results

## Installation

> [!NOTE]
> AgentTest is not yet on PyPI, so install it from source.

**1. Clone the repository**

```bash
git clone https://github.com/omprakash20071125-a11y/AgentTest.git
cd AgentTest
```

**2. Create and activate a virtual environment**

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

**3. Install with development dependencies**

```bash
pip install -e ".[dev]"
```

## Quick Start

### 1. Register an agent

```python
from agenttest import Agent

def my_agent(prompt: str) -> str:
    return f"Hello! You asked: {prompt}"

agent = Agent.from_callable(
    runner=my_agent,
    name="my_agent",
)
```

### 2. Execute the agent

```python
from agenttest import Executor

executor = Executor()

result = executor.execute(
    agent,
    "What is artificial intelligence?",
)

print(result.output)
print(result.success)
print(result.duration)
print(result.trace_id)
```

### 3. Create a test case

```python
from agenttest.testing.case import TestCase

test_case = TestCase(
    name="greeting_test",
    input="Say hello",
    expected_output="Hello! You asked: Say hello",
)
```

### 4. Run the test

```python
from agenttest.testing.runner import TestRunner

runner = TestRunner()

result = runner.run(agent, test_case)

print("Test passed:", result.passed)
print("Actual output:", result.actual_output)

for assertion in result.assertion_results:
    print(assertion.message)
```

### 5. Use assertions

```python
from agenttest.testing.assertions import (
    ContainsAssertion,
    NotContainsAssertion,
)

test_case = TestCase(
    name="response_quality_test",
    input="Explain AI",
    assertions=[
        ContainsAssertion("artificial intelligence"),
        NotContainsAssertion("I don't know"),
    ],
)

result = runner.run(agent, test_case)

print("Test passed:", result.passed)

for assertion in result.assertion_results:
    print(assertion.passed, assertion.message)
```

### 6. Run a test suite

```python
from agenttest import TestSuite

suite = TestSuite(
    name="My Agent Test Suite",
    agent=agent,
    cases=[test_case],
)

result = suite.run()

print("Total tests:", result.total)
print("Passed:", result.passed)
print("Failed:", result.failed)
print("Pass rate:", result.pass_rate)
```

> [!NOTE]
> These examples demonstrate the current API. Advanced evaluation and analysis capabilities are planned for future releases.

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

## Project Structure

```text
agenttest/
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
│       │   ├── assertions.py
│       │   ├── case.py
│       │   ├── runner.py
│       │   └── suite.py
│       └── analysis/
│           └── __init__.py
├── tests/
├── examples/
│   └── simple_agent.py
├── pyproject.toml
├── README.md
└── .gitignore
```

| Package | Responsibility |
|---|---|
| `core` | Agent registration, execution, and configuration |
| `tracing` | Events, traces, collection, and statistics |
| `testing` | Assertions, test cases, runner, and test suites |
| `analysis` | Reserved for future analysis capabilities |

## Running Tests

Run the complete test suite:

```bash
pytest -v
```

Run a specific test file:

```bash
pytest -v tests/test_testing.py
```

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core language |
| Pydantic | Data models and configuration |
| pytest | Testing |
| pytest-asyncio | Asynchronous testing |

## Roadmap

**Completed**

- [x] Agent registration
- [x] Synchronous and asynchronous execution
- [x] Execution tracing
- [x] Trace collection and statistics
- [x] Configurable input/output capture
- [x] Test case abstraction
- [x] Built-in assertions (equality, contains, regex, JSON, Pydantic, numeric, approximate)
- [x] Structured assertion results
- [x] Test runner
- [x] Test suites

**Planned**

- [ ] Additional assertion types
- [ ] Advanced test scenarios and conversation testing
- [ ] LLM-as-a-judge evaluation
- [ ] Response quality evaluation
- [ ] Tool-call and agent trajectory tracing
- [ ] Performance and reliability analysis
- [ ] Security testing for AI agents
- [ ] Automatic failure analysis and recommendations
- [ ] Framework integrations
- [ ] Reports and CLI support

## Vision

AgentTest aims to help developers answer four important questions:

1. **Is my AI agent working correctly?**
2. **How good are its responses?**
3. **Why did my agent fail?**
4. **How can I improve my agent?**

The long-term goal is to build a comprehensive testing and analysis framework for AI agents.

## Contributing

Contributions, ideas, and suggestions are welcome. Since the project is under active development, please open an issue to discuss larger changes before submitting a pull request.

## License

Released under the [MIT License](LICENSE).