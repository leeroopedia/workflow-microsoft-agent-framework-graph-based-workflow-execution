"""Aggregator executor for fan-in patterns.

The AggregatorExecutor collects responses from multiple parallel agent branches
and consolidates them into a single formatted report yielded as workflow output.
"""

import logging
from dataclasses import dataclass

from agent_framework import (
    AgentExecutorResponse,
    Executor,
    WorkflowContext,
    handler,
)
from typing_extensions import Never

logger = logging.getLogger(__name__)


@dataclass
class AggregatedInsights:
    """Container holding per-domain response text from parallel agents."""

    sections: dict[str, str]


class AggregatorExecutor(Executor):
    """Collects parallel agent responses and produces a consolidated report.

    Use this with ``WorkflowBuilder.add_fan_in_edges()`` to gather results
    from multiple agent branches into one output.

    Args:
        id: Unique identifier for this executor node.

    Example:
        >>> aggregator = AggregatorExecutor(id="aggregator")
        >>> builder.add_fan_in_edges([agent_a, agent_b], aggregator)
    """

    def __init__(self, id: str = "aggregator") -> None:
        super().__init__(id=id)

    @handler
    async def aggregate(
        self, results: list[AgentExecutorResponse], ctx: WorkflowContext[Never, str]
    ) -> None:
        """Combine multiple agent responses into a single report.

        Each ``AgentExecutorResponse`` carries the executor ID and the agent's
        text response. The aggregator maps them by ID and formats a readable report.

        Args:
            results: List of responses from parallel agent branches.
            ctx: Workflow context for yielding the final output.
        """
        by_id: dict[str, str] = {}
        for r in results:
            by_id[r.executor_id] = r.agent_response.text
            logger.info("Collected response from executor: %s", r.executor_id)

        insights = AggregatedInsights(sections=by_id)

        lines = ["Consolidated Insights", "=" * 40, ""]
        for name, text in insights.sections.items():
            lines.append(f"[{name}]")
            lines.append(text)
            lines.append("")

        consolidated = "\n".join(lines)
        await ctx.yield_output(consolidated)
