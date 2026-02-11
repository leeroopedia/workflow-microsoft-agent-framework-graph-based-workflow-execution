"""Human-in-the-loop (HITL) workflow: interactive agent with human feedback loop.

This workflow creates a loop between an AI agent and a human operator. The agent
responds, the workflow pauses for human input via ``ctx.request_info()``, and
the human's feedback is routed back to the agent for another turn.

Graph:
    TurnManager <--> AgentExecutor
        |
        +--> (yield_output when human says "done")

Input: a starting prompt string
Output: completion message when the human ends the loop
"""

import logging

from agent_framework import AgentExecutor, Workflow, WorkflowBuilder

from src.executors.turn_manager import TurnManagerExecutor
from src.utils.client_factory import create_chat_client

logger = logging.getLogger(__name__)


def build_hitl_workflow(done_keyword: str = "done") -> Workflow:
    """Build a human-in-the-loop conversational workflow.

    Args:
        done_keyword: The keyword the human types to end the loop.

    Returns:
        A Workflow with a TurnManager and an agent in a feedback loop.
    """
    client = create_chat_client()

    turn_manager = TurnManagerExecutor(id="turn_manager", done_keyword=done_keyword)

    assistant = AgentExecutor(
        client.as_agent(
            instructions=(
                "You are a helpful assistant. Respond to the user's messages "
                "concisely and helpfully. Incorporate any feedback they provide."
            ),
            name="assistant",
        )
    )

    workflow = (
        WorkflowBuilder(start_executor=turn_manager)
        .add_edge(turn_manager, assistant)
        .add_edge(assistant, turn_manager)
    ).build()

    return workflow
