<div align="center">

# 🧪 AgentTest

### A Python framework for testing, tracing, and analyzing AI agents.

Evaluate the reliability and behavior of AI agents through structured test cases, reusable assertions, execution tracing, and performance statistics.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](#tech-stack)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](#license)
[![Tests: 39 passing](https://img.shields.io/badge/tests-39%20passing-brightgreen.svg)](#running-tests)
[![Status: Early Development](https://img.shields.io/badge/status-early%20development-orange.svg)](#roadmap)

[Features](#features) · [Installation](#installation) · [Quick Start](#quick-start) · [Configuration](#configuration) · [Project Structure](#project-structure) · [Roadmap](#roadmap)

</div>

---

## Overview

The goal of AgentTest is to make testing AI agents **as straightforward as testing regular Python applications**.

Register your existing agent, run it through a unified executor, record a trace of what happened, and verify the result with reusable assertions, with no need to rewrite your agent.

```mermaid
flowchart LR
    A[Python Agent] --> B[Executor]
    B --> C[Execution Trace]
    C --> D[Trace Collector]
    D --> E[Statistics]
    B --> F[Test Runner]
    G[Assertions] --> F
    F --> H[Structured Test Results]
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
- [License](#license)

## Features

### 1. Agent Registration

- Register existing Python agent functions
- Support synchronous and asynchronous agents
- Give agents custom names
- No need to rewrite your existing agent implementation

### 2. Agent Execution

- Execute registered agents through a unified executor
- Support synchronous and asynchronous execution
- Capture execution duration
- Handle execution failures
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
- Calculate success rate and average execution duration
- Generate aggregated trace statistics

### 5. Agent Testing

- Create reusable test cases
- Define expected outputs
- Support custom assertions
- Run tests against synchronous and asynchronous agents
- Receive structured test results

### 6. Built-in Assertions

| Assertion | Description |
|---|---|
| `EqualsAssertion` | Checks whether the actual output equals the expected output. |
| `ContainsAssertion` | Checks whether the output contains a specified string. |
| `NotContainsAssertion` | Checks whether the output excludes a specified string. |

Each assertion returns an `AssertionResult` containing:

- Pass/fail status
- Expected value
- Actual value
- Human-readable explanation

## Installation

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

### 5. Use custom assertions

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
│       │   ├── case.py
│       │   ├── runner.py
│       │   └── assertions.py
│       └── analysis/
│           └── __init__.py
├── tests/
│   ├── test_agent.py
│   ├── test_executor.py
│   ├── test_tracing.py
│   ├── test_public_api.py
│   └── test_testing.py
├── examples/
│   └── simple_agent.py
├── pyproject.toml
├── README.md
└── .gitignore
```

## Running Tests

Run the complete test suite:

```bash
pytest -v
```

**Current status:** ✅ 39 tests passing.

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
- [x] Built-in assertions
- [x] Structured assertion results

**Planned**

- [ ] Test suite abstraction
- [ ] Advanced assertion system
- [ ] Agent performance analysis
- [ ] Agent behavior analysis
- [ ] Regression testing
- [ ] Agent reliability evaluation
- [ ] Framework integrations
- [ ] Advanced analysis engine

## Vision

AgentTest aims to become a comprehensive testing and analysis framework for AI agents.

Instead of manually checking agent responses, developers should be able to systematically test agent behavior, identify failures, inspect execution traces, measure performance, and understand where their agents need improvement.

## License

Released under the [MIT License](LICENSE).