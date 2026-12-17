<div align="center">

# 🧪 AgentTest

### A Python framework for testing, tracing, and analyzing AI agents.

Register any Python callable as an agent, execute it through a common interface, capture observable execution traces, and test its behavior.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](#license)
[![Status: Early Development](https://img.shields.io/badge/status-early%20development-orange.svg)](#roadmap)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC.svg)](#running-tests)
[![Linting: Ruff](https://img.shields.io/badge/linting-ruff-D7FF64.svg)](https://github.com/astral-sh/ruff)
[![Types: mypy](https://img.shields.io/badge/types-mypy-2A6DB2.svg)](https://mypy-lang.org/)

[Overview](#overview) · [Installation](#installation) · [Quick Start](#quick-start) · [Features](#features) · [Project Structure](#project-structure) · [Roadmap](#roadmap)

</div>

---

> [!NOTE]
> **Early development.** Core agent registration, execution, tracing, configuration, and basic testing functionality are implemented. APIs may change as the project evolves.

## Table of Contents

- [Overview](#overview)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Features](#features)
  - [1. Agent Registration](#1-agent-registration)
  - [2. Agent Execution](#2-agent-execution)
  - [3. Execution Tracing](#3-execution-tracing)
  - [4. Trace Collection and Statistics](#4-trace-collection-and-statistics)
  - [5. Configurable Input and Output Capture](#5-configurable-input-and-output-capture)
  - [6. Basic Agent Testing](#6-basic-agent-testing)
- [Running Tests](#running-tests)
- [Project Structure](#project-structure)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

AgentTest makes it easier to **test AI agents, inspect their execution, identify failures, and evaluate their behavior**.

It provides a common execution and tracing layer that works with regular Python functions, including synchronous and asynchronous agents, so you can test your existing agents **without rewriting them**.

```mermaid
flowchart LR
    A[Python Agent] --> B[Executor]
    B --> C[Trace Events]
    C --> D[Trace Collector]
    D --> E[Traces & Statistics]
    B --> F[Test Runner]
    F --> G[Test Results]
```

## Installation

> [!IMPORTANT]
> AgentTest is under active development and is **not yet published on PyPI**. For now, install it from source.

**1. Clone the repository**

```bash
git clone https://github.com/YOUR_USERNAME/agenttest.git
cd agenttest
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

Register an agent, execute it, and inspect its trace in a few lines:

```python
from agenttest import Agent, Executor

def support_agent(prompt: str):
    return "Hello! How can I help you?"

agent = Agent.from_callable(runner=support_agent, name="support_agent")

executor = Executor()
result = executor.execute(agent, "Hello")

print(result.output)    # Hello! How can I help you?
print(result.success)   # True
print(result.duration)  # execution time

trace = executor.collector.get_trace(result.trace_id)
print(trace.status)     # completed
```

## Features

**Legend:** ✅ Implemented · 📋 Planned

| Feature | Status |
|---|:---:|
| Agent registration from any Python callable | ✅ |
| Synchronous and asynchronous execution | ✅ |
| Execution results (output, duration, success, errors, trace ID) | ✅ |
| Execution tracing with event recording | ✅ |
| Trace collection, filtering, and statistics | ✅ |
| Configurable input/output capture | ✅ |
| Basic agent testing (exact-match) | ✅ |
| Expressive assertions and evaluations | 📋 |
| Test suites and scenario-based testing | 📋 |
| Trajectory, performance, and reliability analysis | 📋 |

### 1. Agent Registration

Register an existing Python callable as an agent without changing its implementation.

```python
from agenttest import Agent

def support_agent(prompt: str):
    return "Hello! How can I help you?"

agent = Agent.from_callable(
    runner=support_agent,
    name="support_agent",
)
```

### 2. Agent Execution

Execute registered agents through a common interface.

**Synchronous execution**

```python
from agenttest import Executor

executor = Executor()

result = executor.execute(agent, "Hello")

print(result.output)
print(result.success)
print(result.duration)
```

**Asynchronous execution**

```python
import asyncio

async def main():
    result = await executor.execute_async(agent, "Hello")

    print(result.output)
    print(result.success)

asyncio.run(main())
```

Every execution result includes:

| Field | Description |
|---|---|
| `output` | The agent's output |
| `duration` | Execution duration |
| `success` | Whether execution succeeded or failed |
| `error` / error type | Error message and type, when applicable |
| `trace_id` | ID of the trace recorded for this execution |

### 3. Execution Tracing

AgentTest automatically records observable events during agent execution.

**Recorded event types**

| Event | Meaning |
|---|---|
| `agent.started` | The agent began executing |
| `agent.completed` | The agent finished successfully |
| `agent.failed` | The agent raised an error |

**Each trace contains**

- Unique trace ID
- Agent name
- Start timestamp
- Execution events
- Execution status (`completed`, `failed`, or `running`)
- Duration
- Error information, when applicable

```python
trace_id = result.trace_id

trace = executor.collector.get_trace(trace_id)

print(trace.trace_id)
print(trace.agent_name)
print(trace.status)
print(trace.duration)
print(trace.events)
```

### 4. Trace Collection and Statistics

The `TraceCollector` stores traces and provides methods to inspect execution history.

```python
from agenttest import Executor, TraceCollector

collector = TraceCollector()
executor = Executor(collector=collector)

# After executing agents...

print(collector.total_traces)
print(collector.success_count)
print(collector.failure_count)
print(collector.success_rate)
print(collector.average_duration)

print(collector.stats)
```

Retrieve traces by status or agent name:

```python
collector.get_all_traces()
collector.get_failed_traces()
collector.get_completed_traces()
collector.get_traces_by_agent("support_agent")
```

### 5. Configurable Input and Output Capture

Control whether input and output content is stored in execution traces.

```python
from agenttest import AgentTestConfig, Executor

config = AgentTestConfig(
    capture_input=False,
    capture_output=True,
)

executor = Executor(config=config)
```

- Both settings default to `True`.
- Execution metadata, such as timestamps, event types, and execution status, is retained independently of these settings.
- Configuration objects are **immutable** after creation.

### 6. Basic Agent Testing

AgentTest provides a basic testing interface for defining and executing test cases.

**Define a test case**

```python
from agenttest import TestCase

test_case = TestCase(
    name="greeting_test",
    input="Hello",
    expected_output="Hello! How can I help you?",
)
```

**Run a test**

```python
from agenttest import TestRunner

runner = TestRunner()

result = runner.run(agent, test_case)

print(result.passed)
print(result.actual_output)
print(result.expected_output)
print(result.trace_id)
```

**Run a test against an asynchronous agent**

```python
result = await runner.run_async(agent, test_case)

print(result.passed)
```

> [!NOTE]
> The current implementation checks that the actual output **exactly matches** the expected output and that execution succeeded. More expressive assertions are planned.

## Running Tests

Run the project's test suite with pytest:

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
│       │   ├── case.py
│       │   └── runner.py
│       └── analysis/
├── tests/
├── examples/
├── pyproject.toml
├── README.md
└── .gitignore
```

| Package | Responsibility |
|---|---|
| `core` | Agent registration, execution, and configuration |
| `tracing` | Events, traces, collection, and statistics |
| `testing` | Test cases and the test runner |
| `analysis` | Reserved for future analysis capabilities |

## Roadmap

AgentTest is being developed incrementally. Planned areas include:

- [ ] More expressive assertions and test evaluations
- [ ] Test suites and scenario-based testing
- [ ] Agent execution and trajectory analysis
- [ ] Performance and reliability analysis
- [ ] Tool usage and failure analysis
- [ ] Framework integrations
- [ ] Advanced agent evaluation capabilities

> These are planned capabilities, not features currently available.

## Contributing

Contributions, ideas, and feedback are welcome as the project develops. Feel free to open an issue to start a discussion.

## License

Released under the [MIT License](LICENSE).
