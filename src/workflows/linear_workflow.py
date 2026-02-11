"""Linear workflow: a simple two-node text transformation pipeline.

This workflow demonstrates the most basic graph topology: two executor nodes
connected by a single edge. No LLM calls are needed, making it ideal for
verifying framework setup without cloud credentials.

Graph:
    UpperCase --> ReverseText

Input: a plain string
Output: the string uppercased then reversed
"""

from agent_framework import Workflow, WorkflowBuilder

from src.executors.text_transforms import UpperCaseExecutor, reverse_text


def build_linear_workflow() -> Workflow:
    """Create a fresh linear workflow with isolated executor state.

    Returns:
        A Workflow that uppercases then reverses the input text.
    """
    upper = UpperCaseExecutor(id="upper_case")

    workflow = (
        WorkflowBuilder(start_executor=upper)
        .add_edge(upper, reverse_text)
        .build()
    )
    return workflow
