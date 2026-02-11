# Graph-Based Workflow Execution with Microsoft Agent Framework

> Build custom AI agent workflows as directed graphs with conditional routing, parallel fan-out/fan-in, human-in-the-loop pauses, and real-time streaming.

## Overview

### What is this?

This repository demonstrates how to build graph-based workflows using the [Microsoft Agent Framework](https://github.com/microsoft/agent-framework). Instead of using the framework's high-level orchestration builders (SequentialBuilder, ConcurrentBuilder), the graph-based approach gives you full control over the execution topology — you define executor nodes, connect them with typed edges, add conditional branching, and wire in human interaction points.

### Why use this?

High-level orchestration patterns cover common cases (sequential pipelines, parallel fan-out), but many real-world workflows need custom topologies. Graph-based execution lets you:

- **Route dynamically** — classify input and branch to different handlers based on the result
- **Mix node types** — combine LLM agents, deterministic functions, and human approval steps in one graph
- **Parallelize selectively** — fan out to some nodes while keeping others sequential
- **Loop with feedback** — create iterative refinement cycles between agents or between an agent and a human
- **Observe everything** — stream fine-grained lifecycle events without modifying executor code

Without this approach, you'd need to manually orchestrate async agent calls, handle routing logic, implement pause/resume for human input, and build your own event system.

### When to use this?

Use graph-based workflows when:

- The high-level `SequentialBuilder` or `ConcurrentBuilder` don't fit your topology
- You need conditional branching (e.g., spam detection, classification routing)
- You need iterative feedback loops (e.g., review cycles, refinement)
- You need human-in-the-loop steps (e.g., approval gates, interactive Q&A)
- You want mixed graphs with both agent nodes and deterministic function nodes

**Example use cases:**
- Email triage: classify incoming mail and route to reply drafting or spam handling
- Multi-expert analysis: fan out a prompt to research, marketing, and legal agents, then aggregate
- Interactive assistant: loop between an agent and a human until the task is complete
- Quality review pipeline: generate content, review, loop back for edits if needed

---

## Quick Start

### Prerequisites

- Python 3.10+
- For LLM-powered workflows: Azure OpenAI credentials (via `az login`) or an OpenAI API key

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-microsoft-agent-framework-graph-based-workflow-execution.git
cd workflow-microsoft-agent-framework-graph-based-workflow-execution
pip install -r requirements.txt
```

### Basic Usage

**Run the linear workflow (no LLM required):**

```bash
python scripts/run_linear.py --input "hello world"
# Output: DLROW OLLEH
```

**Run the conditional routing workflow (requires LLM credentials):**

```bash
# Azure OpenAI (default)
az login
python scripts/run_conditional.py

# OpenAI
export LLM_PROVIDER=openai
export OPENAI_API_KEY=sk-...
python scripts/run_conditional.py
```

**Run the parallel fan-out/fan-in workflow:**

```bash
python scripts/run_fan_out_fan_in.py --prompt "Launching a new SaaS product for SMBs"
```

**Run the human-in-the-loop workflow:**

```bash
python scripts/run_hitl.py --prompt "Help me brainstorm weekend project ideas"
# Type feedback after each agent response; type 'done' to finish
```

---

## Project Structure

```
workflow-microsoft-agent-framework-graph-based-workflow-execution/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── workflow_config.yaml        # Default workflow parameters
├── src/
│   ├── __init__.py
│   ├── executors/                  # Reusable executor building blocks
│   │   ├── __init__.py
│   │   ├── text_transforms.py      # UpperCase, reverse_text executors
│   │   ├── dispatcher.py           # Fan-out dispatcher executor
│   │   ├── aggregator.py           # Fan-in aggregator executor
│   │   └── turn_manager.py         # Human-in-the-loop turn coordinator
│   ├── workflows/                  # Workflow graph factories
│   │   ├── __init__.py
│   │   ├── linear_workflow.py      # Simple two-node pipeline
│   │   ├── conditional_workflow.py # Spam detection with branching
│   │   ├── fan_out_fan_in_workflow.py  # Parallel expert analysis
│   │   └── hitl_workflow.py        # Interactive human feedback loop
│   └── utils/                      # Shared utilities
│       ├── __init__.py
│       ├── client_factory.py       # LLM client creation from env config
│       └── event_processor.py      # Streaming event display helpers
├── scripts/                        # Entry-point run scripts
│   ├── run_linear.py               # Run linear workflow
│   ├── run_conditional.py          # Run conditional routing workflow
│   ├── run_fan_out_fan_in.py       # Run parallel analysis workflow
│   └── run_hitl.py                 # Run human-in-the-loop workflow
├── examples/                       # Standalone code examples
│   ├── custom_executor.py          # Class-based executor pattern
│   ├── function_executor.py        # @executor decorator pattern
│   └── streaming_agents.py         # Streaming agent output
└── tests/
    └── test_linear_workflow.py     # Unit tests (no LLM required)
```

**Why this structure?** Graph-based workflows have three distinct concerns: (1) the executor nodes that do work, (2) the graph topology that wires them together, and (3) the scripts that run and observe them. Separating `executors/`, `workflows/`, and `scripts/` keeps each concern independently testable and reusable. The `examples/` directory provides focused, self-contained demonstrations of individual framework features.

---

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `LLM_PROVIDER` | `"azure_openai"` (default) or `"openai"` | No |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | For Azure |
| `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME` | Azure deployment name | For Azure |
| `OPENAI_API_KEY` | OpenAI API key | For OpenAI |

### Workflow Config (config/workflow_config.yaml)

| Parameter | Description | Default |
|-----------|-------------|---------|
| `workflow.max_iterations` | Maximum superstep iterations (prevents infinite loops) | `100` |
| `workflow.name` | Name shown in observability output | `"graph-workflow"` |
| `workflow.checkpoint_enabled` | Enable durable state persistence | `false` |
| `agents.provider` | Default LLM provider | `"azure_openai"` |
| `streaming.enabled` | Stream events by default | `true` |

---

## Detailed Usage

### Step 1: Define Executor Nodes

Executors are the processing units of the graph. There are three ways to create them:

**Class-based executor** (for complex logic or state):

```python
from agent_framework import Executor, WorkflowContext, handler

class MyProcessor(Executor):
    @handler
    async def process(self, text: str, ctx: WorkflowContext[str]) -> None:
        result = text.upper()
        await ctx.send_message(result)  # Send to downstream nodes
```

**Function-based executor** (for simple stateless steps):

```python
from agent_framework import WorkflowContext, executor
from typing_extensions import Never

@executor(id="final_step")
async def output_result(text: str, ctx: WorkflowContext[Never, str]) -> None:
    await ctx.yield_output(text)  # Yield as workflow output
```

**Agent executor** (wraps an LLM agent as a graph node):

```python
from agent_framework import AgentExecutor

agent_node = AgentExecutor(
    client.as_agent(name="writer", instructions="You are a writer.")
)
```

### Step 2: Wire with WorkflowBuilder

```python
from agent_framework import WorkflowBuilder

workflow = (
    WorkflowBuilder(start_executor=node_a)
    .add_edge(node_a, node_b)                           # Linear edge
    .add_edge(node_b, node_c, condition=my_condition)    # Conditional edge
    .add_fan_out_edges(node_a, [node_x, node_y])         # Parallel fan-out
    .add_fan_in_edges([node_x, node_y], aggregator)      # Fan-in to aggregator
    .build()
)
```

### Step 3: Add Conditional Routing

Edge conditions are functions that receive the source output and return a boolean:

```python
def is_spam(message):
    result = DetectionResult.model_validate_json(message.agent_response.text)
    return result.is_spam

builder.add_edge(detector, spam_handler, condition=is_spam)
```

### Step 4: Implement Human-in-the-Loop

Use `ctx.request_info()` to pause and `workflow.run(responses=...)` to resume:

```python
# In the executor:
await ctx.request_info(
    request_data=HumanFeedbackRequest(prompt="Your feedback?"),
    response_type=str,
)

# In the application loop:
stream = workflow.run(stream=True, responses={request_id: user_input})
```

### Step 5: Run with Streaming

```python
async for event in workflow.run("input", stream=True):
    if event.type == "output":
        print(event.data)
    elif event.type == "executor_invoked":
        print(f"Running: {event.executor_id}")
    elif event.type == "request_info":
        # Handle human-in-the-loop
        pass
```

---

## Development

### Running Tests

```bash
pip install pytest pytest-asyncio
pytest tests/
```

The linear workflow tests run without LLM credentials.

### Code Style

This project follows standard Python conventions with type hints on all function signatures.

```bash
pip install ruff
ruff check src/ scripts/ examples/
```

---

## References

- [Microsoft Agent Framework (GitHub)](https://github.com/microsoft/agent-framework) — Source repository
- [Agent Framework Documentation](https://learn.microsoft.com/en-us/agent-framework/) — Official docs
- [Workflow User Guide](https://learn.microsoft.com/en-us/agent-framework/user-guide/workflows/orchestrations/overview) — Workflow orchestration guide

---

## License

This project is provided under the MIT License. See the [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) repository for the framework's own license terms.
