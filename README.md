<div align="center">

# 🧪 AgentTest

### Test, evaluate, debug, and understand your AI agents.

An open-source Python framework for executing agents, capturing execution traces, inspecting failures, and measuring how reliably your agents actually work.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](#license)
[![Status: Early Development](https://img.shields.io/badge/status-early%20development-orange.svg)](#roadmap)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC.svg)](#testing)
[![Linting: Ruff](https://img.shields.io/badge/linting-ruff-D7FF64.svg)](https://github.com/astral-sh/ruff)
[![Types: mypy](https://img.shields.io/badge/types-mypy-2A6DB2.svg)](https://mypy-lang.org/)

[Overview](#overview) · [Features](#features) · [Installation](#installation) · [Quick Start](#quick-start) · [Architecture](#architecture) · [Roadmap](#roadmap)

</div>

---

> [!NOTE]
> **Early development.** AgentTest is actively being built. The current focus is the core execution and tracing infrastructure. APIs may change as the project evolves.

## Table of Contents

- [Overview](#overview)
- [Why AgentTest?](#why-agenttest)
- [What We're Building](#what-were-building)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Testing](#testing)
- [Technology Stack](#technology-stack)
- [Roadmap](#roadmap)
- [Design Principles](#design-principles)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

AgentTest gives developers a structured way to **execute agents, capture execution traces, inspect failures, evaluate outputs, and understand agent behavior**.

Whether you're building a simple Python agent or a complex multi-agent system, AgentTest helps you understand not just *whether* your agent works, but *how reliably* it works.

## Why AgentTest?

Testing traditional software is straightforward: provide an input, execute a function, verify the output. AI agents introduce additional challenges:

| Challenge | Why it matters |
|---|---|
| **Non-deterministic outputs** | The same input can produce different results between runs. |
| **Multi-step execution** | Agents often perform several steps before producing an answer. |
| **Failures at any stage** | A problem can occur anywhere in the execution, not just at the end. |
| **Latency and reliability** | Speed and consistency are part of agent quality. |
| **Success ≠ quality** | A technically successful run does not guarantee a good answer. |

AgentTest addresses these challenges through a unified testing and analysis framework.

## What We're Building

AgentTest combines two major capabilities.

### 1. Agent Testing Framework

A pytest-inspired testing experience for AI agents.

- Functional testing of agent outputs
- Custom assertions and evaluation criteria
- Scenario-based testing
- Regression testing
- Support for synchronous and asynchronous agents

### 2. Agent Analysis Engine

An observability and diagnostic engine for understanding agent execution.

- Execution tracing and event collection
- Input and output inspection
- Execution time and performance analysis
- Failure diagnosis
- Agent trajectory analysis
- Quality evaluation
- Reliability and security testing
- Memory behavior analysis

## Features

The initial implementation focuses on the core execution and tracing layer.

**Legend:** ✅ Implemented · 🚧 In progress · 📋 Planned

| Feature | Status |
|---|:---:|
| Register a Python callable as an agent | ✅ |
| Synchronous agent execution | ✅ |
| Asynchronous agent execution | ✅ |
| Execution duration measurement | ✅ |
| Success and failure tracking | ✅ |
| Trace event collection | ✅ |
| Trace storage and retrieval | ✅ |
| Filter traces by status | ✅ |
| Filter traces by agent | ✅ |
| Configurable input/output capture | 🚧 |
| Agent testing API | 📋 |
| Evaluation engine | 📋 |
| Trajectory analysis | 📋 |
| Performance benchmarking | 📋 |
| Reliability and security testing | 📋 |

## Installation

> [!IMPORTANT]
> AgentTest is under active development and is **not yet published on PyPI**. For now, install it from source.

**1. Clone the repository**

```bash
git clone https://github.com/YOUR_USERNAME/agenttest.git
cd agenttest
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

The following illustrates the intended API using the current execution layer.

### Run an agent

```python
from agenttest.core.agent import Agent
from agenttest.core.executor import Executor

# Define an ordinary Python agent
def research_agent(prompt: str) -> str:
    return f"Research result for: {prompt}"

# Register the agent
agent = Agent.from_callable(
    research_agent,
    name="ResearchAgent",
)

# Create an executor and run the agent
executor = Executor()
result = executor.execute(agent, "Explain Retrieval-Augmented Generation")

print(result.output)
print(result.success)
print(result.duration)
print(result.trace_id)
```

### Inspect execution traces

```python
from agenttest.core.executor import Executor
from agenttest.tracing.collector import TraceCollector

collector = TraceCollector()
executor = Executor(collector=collector)

result = executor.execute(agent, "Explain RAG")
trace = collector.get_trace(result.trace_id)

print(trace.status)
print(trace.event_count)
print(trace.events)
```

## Architecture

AgentTest is developed as a modular Python library designed to support different agent frameworks **without requiring developers to rewrite their existing agents**.

### Project structure

```text
agenttest/
├── src/
│   └── agenttest/
│       ├── core/
│       │   ├── agent.py
│       │   ├── executor.py
│       │   └── config.py
│       ├── tracing/
│       │   ├── events.py
│       │   ├── trace.py
│       │   └── collector.py
│       ├── testing/
│       └── analysis/
├── tests/
├── examples/
├── pyproject.toml
└── README.md
```

### Core execution flow

```mermaid
flowchart TD
    A[Python Agent] --> B[Executor]
    B --> C[Agent Execution]
    C --> D[Trace Events]
    D --> E[Trace Collector]
    E --> F[Execution Traces]
    F --> G[Analysis Engine]
```

## Testing

Run the test suite:

```bash
pytest -v test/
```

AgentTest uses **pytest** and **pytest-asyncio** for its development tests.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core framework |
| Pydantic | Data models and configuration |
| pytest | Testing |
| pytest-asyncio | Asynchronous testing |
| Ruff | Code quality and linting |
| Mypy | Static type checking |

## Roadmap

AgentTest is being developed incrementally.

**Foundation**

- [x] Project setup and package structure
- [x] Agent registration
- [x] Synchronous execution
- [x] Asynchronous execution
- [x] Execution result tracking

**Tracing**

- [x] Core trace models
- [x] Trace collection and filtering
- [ ] Configurable input/output capture
- [ ] Advanced trace management

**Testing & Evaluation**

- [ ] Agent testing API
- [ ] Custom assertions
- [ ] Evaluation engine

**Analysis**

- [ ] Trajectory analysis
- [ ] Performance benchmarking
- [ ] Reliability testing
- [ ] Security testing
- [ ] Agent memory testing

**Ecosystem**

- [ ] Framework integrations
- [ ] CLI and reporting

## Design Principles

| Principle | Description |
|---|---|
| **Framework agnostic** | Test your agents without being locked into a single framework. |
| **Observable execution** | Analyze observable execution behavior rather than pretending to access hidden model reasoning. |
| **Modular architecture** | Testing, tracing, evaluation, and analysis remain independently understandable components. |
| **Developer experience** | The API should feel natural to Python developers and fit existing workflows. |
| **Reliable testing** | Tests should help developers identify regressions and understand failures. |

## Contributing

AgentTest is in its early development stage. Contributions, suggestions, and discussions will become increasingly valuable as the core APIs stabilize.

In the meantime, feel free to open an issue to share ideas or feedback.

## License

Released under the [MIT License](LICENSE).