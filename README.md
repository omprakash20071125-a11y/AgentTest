<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/agenttest-logo-dark.svg">
    <img alt="AgentTest" src="assets/agenttest-logo-light.svg" width="520">
  </picture>
</p>

### A Python testing, evaluation, and observability framework for AI agents

**Test · Evaluate · Trace · Benchmark · Analyze**

A framework-independent library for systematically testing and evaluating AI agents, making them as structured and reliable to test as traditional software.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](#tech-stack)
[![Assertions: 19](https://img.shields.io/badge/assertions-19-purple.svg)](#assertions)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC.svg)](#development)
[![Status: Alpha](https://img.shields.io/badge/status-alpha-orange.svg)](#project-status)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

[Installation](#installation) · [Quick Start](#quick-start) · [Testing](#testing-agents) · [Evaluation](#evaluation-engine) · [Tracing](#advanced-tracing) · [Performance](#performance-testing) · [Analysis](#automatic-analysis-engine) · [Roadmap](#roadmap)

</div>

---

> [!NOTE]
> **AgentTest is in active development (alpha).**
> The initial release is intended for experimentation and developer feedback. Some APIs may evolve as the project matures.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Testing Agents](#testing-agents)
- [Evaluation Engine](#evaluation-engine)
- [Advanced Tracing](#advanced-tracing)
- [Performance Testing](#performance-testing)
- [Automatic Analysis Engine](#automatic-analysis-engine)
- [Configuration](#configuration)
- [Public API](#public-api)
- [Project Structure](#project-structure)
- [Development](#development)
- [Tech Stack](#tech-stack)
- [Roadmap](#roadmap)
- [Project Status](#project-status)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

Testing AI agents introduces challenges that traditional unit testing does not fully address:

- Agent outputs may be **non-deterministic**.
- Conversations span **multiple interactions**.
- Agents **invoke tools** and call LLMs.
- Execution quality involves more than checking whether a function returned the expected value.

AgentTest addresses these challenges with structured execution, assertions, test suites, multi-turn conversation and scenario testing, evaluation engines, execution tracing, performance benchmarking, and automatic analysis.

### Architecture

```mermaid
flowchart TD
    A[Python Agent] --> B[AgentTest Executor]

    B --> C[Execution Tracing]
    B --> D[Testing Engine]
    B --> E[Performance Engine]

    D --> F[Assertions]
    D --> G[Test Suites]
    D --> H[Conversation Testing]
    D --> I[Scenario Testing]

    C --> J[Trace Collector]
    J --> K[Trace Statistics]
    J --> L[Automatic Analysis]

    E --> M[Performance Results]
    M --> L

    N[Evaluation Engine] --> O[Deterministic Evaluators]
    N --> P[Semantic Evaluators]
    N --> Q[LLM-as-a-Judge]

    D --> R[Structured Results]
    N --> R
    L --> S[Analysis Reports]
```

## Features

### Implemented

| Module | Capabilities |
|---|---|
| **Agent execution** | Agent registration; synchronous and asynchronous execution |
| **Testing** | Test cases, test runners, test suites |
| **Assertions** | 19 built-in assertion types and custom assertions |
| **Parameterized testing** | Generate multiple test cases from input/output pairs |
| **Fixtures** | Static and dynamic fixtures, fixture scopes, cleanup |
| **Conversation testing** | Multi-turn conversations with history preservation |
| **Scenario testing** | Multi-step agent scenarios and execution control |
| **Evaluation** | Deterministic, semantic, and LLM-based evaluation |
| **Advanced tracing** | Agent, tool, and LLM call events |
| **Trace statistics** | Execution counts, success rates, and duration statistics |
| **Performance testing** | Repeated execution, concurrency, latency percentiles |
| **Benchmarking** | Aggregate and compare performance results |
| **Automatic analysis** | Execution failure, latency, tool failure, and LLM failure analysis |
| **Reporting** | Structured JSON and Markdown analysis reports |

### Planned

- Regression detection and baseline comparisons
- Security and prompt injection testing
- Agent memory evaluation
- Deeper root-cause analysis
- More framework integrations
- Persistent result storage
- CLI and dashboard
- Pytest integration

See the [Roadmap](#roadmap) for details.

---

## Installation

> [!NOTE]
> AgentTest is not yet published on PyPI. PyPI installation will be available after the first package release.

**1. Clone the repository and create a virtual environment**

```bash
git clone https://github.com/omprakash20071125-a11y/AgentTest.git
cd AgentTest
python -m venv .venv
```

**2. Activate the virtual environment**

| Platform | Command |
|---|---|
| macOS / Linux | `source .venv/bin/activate` |
| Windows | `.venv\Scripts\activate` |

**3. Install AgentTest**

```bash
pip install -e .
```

For development (includes testing and linting tools):

```bash
pip install -e ".[dev]"
```

Install from PyPI

AgentTest is published:

```bash
pip install agenttest-framework
```
---

## Quick Start

The following example demonstrates the basic AgentTest workflow.

### 1. Register an agent

```python
from agenttest import Agent

def my_agent(prompt: str) -> str:
    return f"You asked: {prompt}"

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
    agent=agent,
    prompt="Hello, how are you?",
)

print(result.output)
print(result.success)
print(result.duration)
print(result.trace_id)
```

### 3. Create and execute a test

```python
from agenttest import (
    TestCase,
    TestRunner,
    EqualsAssertion,
)

test_case = TestCase(
    name="greeting_test",
    input="Hello",
    assertions=[
        EqualsAssertion(expected="You asked: Hello"),
    ],
)

runner = TestRunner()

result = runner.run(
    agent=agent,
    test_case=test_case,
)

print("Passed:", result.passed)
print("Output:", result.actual_output)
```

AgentTest returns **structured test results** instead of requiring you to inspect agent outputs manually.

---

## Testing Agents

### Assertions

AgentTest provides **19 built-in assertion types**.

| Category | Assertion | Description |
|---|---|---|
| **Text** | `EqualsAssertion` | Checks exact equality |
| | `ContainsAssertion` | Checks whether output contains a value |
| | `NotContainsAssertion` | Checks whether output excludes a value |
| | `RegexAssertion` | Validates output using a regular expression |
| **Structure** | `JSONAssertion` | Validates JSON output |
| | `JSONPathAssertion` | Validates values using JSONPath |
| | `PydanticModelAssertion` | Validates output against a Pydantic model |
| | `TypeAssertion` | Validates output type |
| **Numeric** | `NumericAssertion` | Checks numeric ranges |
| | `ApproximateAssertion` | Checks approximate numeric equality |
| | `GreaterThanAssertion` | Checks whether output exceeds a value |
| | `LessThanAssertion` | Checks whether output is below a value |
| **Size** | `LengthAssertion` | Validates output length |
| | `EmptyAssertion` | Checks whether output is empty |
| | `NotEmptyAssertion` | Checks whether output is non-empty |
| **Composite** | `AllOfAssertion` | Requires all child assertions to pass |
| | `AnyOfAssertion` | Requires at least one child assertion to pass |
| | `NotAssertion` | Negates another assertion |
| **Custom** | `CustomAssertion` | Allows custom validation logic |

#### Combining assertions

Multiple assertions can be combined using composite assertions.

```python
from agenttest import (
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

#### Custom assertions

Provide your own validation function. Errors raised inside a custom check are reported as failed assertion results.

```python
from agenttest import CustomAssertion

assertion = CustomAssertion(
    check=lambda output: (
        isinstance(output, dict)
        and output.get("confidence", 0) > 0.8
    ),
    description="Confidence must exceed 0.8",
)

result = assertion.evaluate({"confidence": 0.95})

print(result.passed)
```

### Parameterized Testing

Generate multiple test cases without defining each one manually.

```python
from agenttest import TestCase

cases = TestCase.parametrize(
    name="greeting",
    cases=[
        ("Hello", "You asked: Hello"),
        ("Hi", "You asked: Hi"),
        ("Good morning", "You asked: Good morning"),
    ],
)

print(len(cases))  # 3, with uniquely named test cases
```

### Test Suites

Group multiple test cases and execute them against an agent.

```python
from agenttest import Agent, TestCase, TestSuite

def my_agent(prompt):
    return f"You asked: {prompt}"

agent = Agent.from_callable(my_agent)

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
    cases=cases,
)

result = suite.run()

print("Total:", result.total)
print("Passed:", result.passed)
print("Failed:", result.failed)
print("Pass rate:", result.pass_rate)
```

Test suites also support:

- Multiple assertions per test case
- Test dependencies and dependency failure propagation
- Setup and teardown hooks
- Tags and filtering
- Static and dynamic fixtures
- Synchronous and asynchronous execution
- Skipped test cases

### Fixtures

Fixtures manage reusable test resources, so shared objects don't have to be rebuilt in every test case.

| Capability | Details |
|---|---|
| **Types** | Static fixtures and dynamic fixture creation |
| **Scopes** | Function, suite, and session |
| **Lifecycle** | Caching and cleanup |
| **Execution** | Synchronous and asynchronous support |

### Scenario Testing

Define multi-step workflows involving an agent.

```python
from agenttest import (
    Agent,
    ScenarioStep,
    ScenarioTestCase,
    ScenarioRunner,
    ContainsAssertion,
)

def assistant(prompt):
    if "weather" in prompt.lower():
        return "The weather is sunny."
    return "How can I help?"

agent = Agent.from_callable(assistant, name="assistant")

scenario = ScenarioTestCase(
    name="weather_scenario",
    steps=[
        ScenarioStep(
            name="ask_weather",
            input="What is the weather?",
            assertions=[ContainsAssertion(expected="sunny")],
        ),
    ],
)

runner = ScenarioRunner()

result = runner.run(
    agent=agent,
    scenario=scenario,
)

print(result.passed)
```

Scenario testing supports:

- Multiple sequential steps
- Conversation history
- Per-step assertions and results
- Synchronous and asynchronous execution
- Stop-on-failure and continue-on-failure behavior

### Conversation Testing

Evaluate agent behavior across multiple turns. Conversational agents receive the current prompt and the previous `history`.

```python
from agenttest import Agent
from agenttest.testing.conversation import (
    ConversationTurn,
    ConversationTestCase,
    ConversationRunner,
)

def conversational_agent(prompt, history):
    if "What is my name?" in prompt:
        return "Your name is Rahul."

    return "Nice to meet you, Rahul!"

agent = Agent.from_callable(
    conversational_agent,
    name="memory_agent",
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

Conversation testing preserves conversation history and supports per-turn assertions and expected outputs.

---

## Evaluation Engine

Assertions are ideal when expected outputs are known. However, AI agents frequently produce **different but semantically equivalent** responses. The evaluation engine scores outputs using several strategies.

| Strategy | Evaluators |
|---|---|
| **Deterministic** | `ExactMatchEvaluator`, `KeywordCoverageEvaluator`, `LengthEvaluator`, `NumericEvaluator` |
| **Semantic** | `SemanticSimilarityEvaluator` |
| **LLM-as-a-Judge** | `LLMJudgeEvaluator`, `CorrectnessEvaluator`, `RelevanceEvaluator`, `CompletenessEvaluator`, `CoherenceEvaluator`, `GroundednessEvaluator` |

Evaluation results provide structured scores, pass/fail status, reasons, and additional details.

### Semantic Similarity

`SemanticSimilarityEvaluator` compares outputs using an embedding function that you supply. AgentTest does not require a particular embedding provider.

```python
from agenttest import SemanticSimilarityEvaluator

def embedding_function(text):
    # Replace with an actual embedding model.
    return your_embedding_model.encode(text)

evaluator = SemanticSimilarityEvaluator(
    embedding_function=embedding_function,
    expected="Python is a programming language.",
    threshold=0.8,
)

result = evaluator.evaluate("Python is a language used for programming.")

print(result.score)
print(result.passed)
print(result.normalized_score)
```

### LLM-as-a-Judge

`LLMJudgeEvaluator` evaluates outputs through an externally supplied judge callback, which keeps AgentTest provider-independent.

```python
from agenttest import LLMJudgeEvaluator

def judge(prompt):
    # Call your preferred LLM provider here.
    response = your_llm_client.generate(prompt)

    return {
        "score": response.score,
        "reason": response.reason,
    }

evaluator = LLMJudgeEvaluator(
    judge=judge,
    criterion="Evaluate the correctness of the answer.",
    threshold=0.8,
)

result = evaluator.evaluate(
    output="Python is a programming language.",
    expected="Python is a programming language.",
)

print(result.score)
print(result.passed)
print(result.reason)
```

### Evaluation Suites

Group multiple evaluators into a single suite. Evaluation suites also support asynchronous evaluation.

```python
from agenttest import (
    EvaluationSuite,
    ExactMatchEvaluator,
    KeywordCoverageEvaluator,
)

evaluators = [
    ExactMatchEvaluator(expected="Python is a programming language."),
    KeywordCoverageEvaluator(
        keywords=["Python", "programming"],
        threshold=0.8,
    ),
]

suite = EvaluationSuite(
    name="response_quality",
    evaluators=evaluators,
    pass_threshold=0.8,
)

result = suite.evaluate(output="Python is a programming language.")

print("Passed:", result.passed)
print("Average score:", result.average_score)
print("Pass rate:", result.pass_rate)
```

---

## Advanced Tracing

AgentTest provides structured execution tracing to inspect **observable** agent activity.

> [!NOTE]
> AgentTest does not inspect hidden model reasoning. Tracing is based on observable execution and explicitly instrumented events.

### Basic Execution Tracing

```python
from agenttest import Executor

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

### Trace Information

| Field | Description |
|---|---|
| Trace ID | Unique identifier of the execution |
| Agent name | Name of the executed agent |
| Start timestamp | When the execution began |
| Execution events | Ordered events recorded during execution |
| Execution status | Outcome of the execution |
| Duration | Total execution time |
| Error message and type | Failure details, when applicable |

### Advanced Event Tracking

Structured event types are available for tool and LLM activity:

| Tool call events | LLM call events |
|---|---|
| Tool call started | LLM call started |
| Tool call completed | LLM call completed |
| Tool call failed | LLM call failed |

Events can include details such as tool names, call IDs, model names, providers, durations, and token usage. You instrument observable tool and LLM activity using the tracing APIs.

### Trace Serialization

Traces can be serialized into dictionaries and JSON.

```python
trace_id = result.trace_id

# Retrieve the trace from the collector.
trace = collector.get_trace(trace_id)

if trace:
    print(trace.to_dict())
    print(trace.to_json())
```

---

## Performance Testing

The performance engine runs agents repeatedly, and concurrently in asynchronous mode, to help you understand latency, reliability, and behavior under load.

### PerformanceRunner

`PerformanceRunner` supports repeated execution and asynchronous concurrent execution. The resulting `PerformanceResult` provides:

| Category | Metrics |
|---|---|
| **Volume** | Total iterations, successful runs, failed runs |
| **Reliability** | Success rate, failure rate, execution errors |
| **Latency** | Average, minimum, maximum, and median duration |
| **Tail latency** | P90, P95, and P99 latency |

### Benchmarking

`BenchmarkResult` aggregates performance results, including total runs, successful and failed runs, success rate, average duration, P95 latency, and the individual performance results. Performance results can also be serialized into JSON.

---

## Automatic Analysis Engine

A main goal of AgentTest is to go beyond collecting results and help you **understand potential problems** in your agents. The analysis engine examines execution traces and performance results to identify issues and generate recommendations.

### AgentAnalyzer

```python
from agenttest import AgentAnalyzer

analyzer = AgentAnalyzer(
    slow_threshold=2.0,
    failure_rate_threshold=20.0,
)

report = analyzer.analyze(collector=executor.collector)

print("Total findings:", report.total_findings)
print("Critical:", report.critical_count)
print("Warnings:", report.warning_count)
print("Info:", report.info_count)
```

Performance results can be analyzed as well:

```python
performance_report = analyzer.analyze_performance(performance_result)

print(performance_report.to_dict())
```

### Detected Issues

| Category | Description |
|---|---|
| Execution failure | Detects failed agent executions |
| High latency | Detects executions exceeding configured duration thresholds |
| Tool failure | Detects failed tool calls |
| LLM failure | Detects failed LLM calls |
| Performance failure rate | Detects excessive failed benchmark runs |
| Average latency | Identifies high average execution duration |
| P95 latency | Identifies high tail latency |

### Analysis Findings

Each `AnalysisFinding` includes a category, severity, message, recommendation, an optional trace ID, and additional details.

| Severity | Meaning |
|---|---|
| `critical` | Serious problem requiring attention |
| `warning` | Potential problem worth investigating |
| `info` | Informational observation |

### Analysis Reports

Reports can be serialized to dictionaries, JSON, and Markdown, making results easy to inspect, share, and integrate into other workflows.

```python
report_dict = report.to_dict()
report_json = report.to_json()
report_markdown = report.to_markdown()

print(report_markdown)
```

> [!NOTE]
> The current analysis engine is rule-based. More advanced root-cause analysis and intelligent recommendations are planned for future releases.

---

## Configuration

Control whether agent inputs and outputs are recorded in execution traces.

```python
from agenttest import AgentTestConfig, Executor

config = AgentTestConfig(
    capture_input=True,
    capture_output=True,
)

executor = Executor(config=config)
```

| Option | Default | Description |
|---|:---:|---|
| `capture_input` | `True` | Store agent inputs in traces |
| `capture_output` | `True` | Store agent outputs in traces |

Configuration is **immutable** after creation. Essential execution metadata is captured independently of these options.

---

## Public API

AgentTest exposes its primary functionality through the root package.

```python
from agenttest import (
    Agent,
    AgentTestConfig,
    Executor,

    TestCase,
    TestRunner,
    TestSuite,

    ScenarioTestCase,
    ScenarioRunner,

    EvaluationSuite,
    SemanticSimilarityEvaluator,
    LLMJudgeEvaluator,

    TraceCollector,

    PerformanceRunner,
    BenchmarkResult,

    AgentAnalyzer,
    AnalysisReport,
)
```

Subpackage imports are also supported for more granular access.

---

## Project Structure

```text
AgentTest/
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
│       │   ├── suite.py
│       │   ├── conversation.py
│       │   ├── scenario.py
│       │   └── fixtures.py
│       ├── evaluation/
│       │   ├── base.py
│       │   ├── deterministic.py
│       │   ├── semantic.py
│       │   ├── llm_judge.py
│       │   ├── judges.py
│       │   └── suite.py
│       ├── performance/
│       │   ├── runner.py
│       │   └── benchmark.py
│       └── analysis/
│           ├── analyzer.py
│           └── report.py
├── assets/
│   └── logo.svg
├── tests/
├── examples/
├── pyproject.toml
├── README.md
└── LICENSE
```

| Package | Responsibility |
|---|---|
| `core` | Agent registration, execution, and configuration |
| `tracing` | Execution events, traces, collection, and statistics |
| `testing` | Assertions, test cases, suites, fixtures, and scenarios |
| `evaluation` | Deterministic, semantic, and LLM-based evaluation |
| `performance` | Performance execution and benchmarking |
| `analysis` | Automatic failure and performance analysis |

---

## Development

| Task | Command |
|---|---|
| Install development dependencies | `pip install -e ".[dev]"` |
| Run the complete test suite | `pytest -v` |
| Run a specific test module | `pytest tests/test_testing.py -v` |
| Lint with Ruff | `ruff check src tests` |
| Build distributions | `python -m build` |
| Validate distributions | `python -m twine check dist/*` |

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core language |
| Pydantic | Data validation and configuration |
| pytest | Testing |
| pytest-asyncio | Asynchronous testing |
| Hatchling | Package building |
| Ruff | Linting |

AgentTest aims to keep its core **lightweight and provider-independent**.

---

## Roadmap

**Legend:** ✅ Completed · ⬜ Planned

<details open>
<summary><b>1. Advanced Testing</b></summary>

- [x] Assertions and composite assertions
- [x] Test cases and test suites
- [x] Parameterized testing
- [x] Fixtures and fixture scopes
- [x] Test dependencies and failure propagation
- [x] Scenario testing
- [x] Conversation testing
- [ ] More advanced test generation

</details>

<details open>
<summary><b>2. Evaluation Engine</b></summary>

- [x] Deterministic evaluators
- [x] Semantic similarity evaluation
- [x] LLM-as-a-judge
- [x] Correctness, relevance, and completeness
- [x] Groundedness and coherence
- [x] Evaluation suites
- [ ] Additional domain-specific evaluators

</details>

<details open>
<summary><b>3. Advanced Tracing</b></summary>

- [x] Agent execution tracing
- [x] Tool call event models
- [x] LLM call event models
- [x] Trace serialization
- [x] Trace statistics
- [ ] Automatic framework instrumentation
- [ ] Nested spans and distributed tracing

</details>

<details open>
<summary><b>4. Performance and Reliability</b></summary>

- [x] Repeated execution
- [x] Concurrent execution
- [x] Latency percentiles
- [x] Performance benchmarking
- [ ] Token and cost tracking
- [ ] Timeout and retry testing
- [ ] Long-running stability testing

</details>

<details open>
<summary><b>5. Automatic Analysis</b></summary>

- [x] Execution failure analysis
- [x] Failure-rate analysis
- [x] Latency analysis
- [x] Tool failure analysis
- [x] LLM failure analysis
- [x] Performance analysis
- [x] Markdown and JSON reporting
- [ ] Advanced root-cause analysis
- [ ] Regression detection
- [ ] Intelligent recommendations

</details>

<details open>
<summary><b>6. Security and Memory Testing</b></summary>

- [ ] Prompt injection testing
- [ ] Jailbreak testing
- [ ] Sensitive information leakage
- [ ] Tool permission testing
- [ ] Memory retrieval evaluation
- [ ] Memory consistency testing

</details>

<details open>
<summary><b>7. Integrations</b></summary>

- [ ] LangChain
- [ ] LangGraph
- [ ] CrewAI
- [ ] AutoGen
- [ ] OpenAI Agents SDK
- [ ] PydanticAI
- [ ] Custom Python agents

</details>

<details open>
<summary><b>8. Developer Experience</b></summary>

- [x] Structured results
- [x] JSON serialization
- [x] Markdown analysis reports
- [ ] HTML reports
- [ ] Persistent storage
- [ ] CLI
- [ ] Pytest integration
- [ ] Dashboard

</details>

---

## Project Status

**Current target: AgentTest v0.1.0**

The initial release focuses on providing a useful foundation for:

- Testing agent outputs
- Evaluating response quality
- Testing multi-turn interactions
- Inspecting execution traces
- Benchmarking agent performance
- Identifying common execution and performance problems

The long-term vision is a comprehensive testing and automatic analysis platform for AI agents, independent of the underlying agent framework or LLM provider.

---

## Contributing

Contributions, suggestions, bug reports, and feedback are welcome. If you find an issue or have an idea for improving AgentTest:

1. Open an issue describing the problem or proposal.
2. Discuss larger changes before implementation.
3. Submit a pull request with relevant tests.

Please ensure the test suite passes before submitting changes.

---

## License

AgentTest is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

<div align="center">

**Built for developers who want to make AI agents more testable, reliable, and observable.**

⭐ If you find AgentTest useful, consider starring the repository.

</div>