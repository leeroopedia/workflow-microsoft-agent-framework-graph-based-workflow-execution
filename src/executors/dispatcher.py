"""Dispatcher executor for fan-out patterns.

The DispatchExecutor wraps an incoming prompt into an AgentExecutorRequest and
broadcasts it to all downstream agent executor nodes connected via fan-out edges.
"""

from agent_framework import (
    AgentExecutorRequest,
    Executor,
    Message,
    WorkflowContext,
    handler,
)


class DispatchExecutor(Executor):
    """Broadcasts a user prompt to all downstream agent executors.

    Use this with ``WorkflowBuilder.add_fan_out_edges()`` to send the same
    prompt to multiple parallel agent branches.

    Args:
        id: Unique identifier for this executor node.

    Example:
        >>> dispatcher = DispatchExecutor(id="dispatcher")
        >>> builder.add_fan_out_edges(dispatcher, [agent_a, agent_b])
    """

    def __init__(self, id: str = "dispatcher") -> None:
        super().__init__(id=id)

    @handler
    async def dispatch(self, prompt: str, ctx: WorkflowContext[AgentExecutorRequest]) -> None:
        """Wrap the prompt as a user message and send it downstream.

        Args:
            prompt: The user's input text.
            ctx: Workflow context for sending messages.
        """
        initial_message = Message("user", text=prompt)
        await ctx.send_message(
            AgentExecutorRequest(messages=[initial_message], should_respond=True)
        )
