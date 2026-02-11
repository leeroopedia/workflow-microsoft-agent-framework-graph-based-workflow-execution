"""Fan-out / fan-in workflow: parallel expert analysis with aggregation.

This workflow dispatches a prompt to multiple domain-expert agents in parallel,
then aggregates their responses into a consolidated report.

Graph:
    Dispatcher --fan-out--> [Researcher, Marketer, Legal] --fan-in--> Aggregator

Input: a plain string prompt
Output: a consolidated multi-perspective report
"""

import logging

from agent_framework import AgentExecutor, Workflow, WorkflowBuilder

from src.executors.dispatcher import DispatchExecutor
from src.executors.aggregator import AggregatorExecutor
from src.utils.client_factory import create_chat_client

logger = logging.getLogger(__name__)


def build_fan_out_fan_in_workflow() -> Workflow:
    """Build a parallel fan-out/fan-in workflow with three expert agents.

    Returns:
        A Workflow that dispatches to researcher, marketer, and legal agents
        then aggregates their outputs.
    """
    client = create_chat_client()

    dispatcher = DispatchExecutor(id="dispatcher")
    aggregator = AggregatorExecutor(id="aggregator")

    researcher = AgentExecutor(
        client.as_agent(
            instructions=(
                "You are an expert market and product researcher. "
                "Given a prompt, provide concise, factual insights, opportunities, and risks."
            ),
            name="researcher",
        )
    )

    marketer = AgentExecutor(
        client.as_agent(
            instructions=(
                "You are a creative marketing strategist. "
                "Craft compelling value propositions and target messaging for the prompt."
            ),
            name="marketer",
        )
    )

    legal = AgentExecutor(
        client.as_agent(
            instructions=(
                "You are a cautious legal and compliance reviewer. "
                "Highlight constraints, disclaimers, and policy concerns for the prompt."
            ),
            name="legal",
        )
    )

    workflow = (
        WorkflowBuilder(start_executor=dispatcher)
        .add_fan_out_edges(dispatcher, [researcher, marketer, legal])
        .add_fan_in_edges([researcher, marketer, legal], aggregator)
        .build()
    )
    return workflow
