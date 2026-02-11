"""Simple text transformation executors demonstrating the Executor base class pattern.

These executors show how to subclass Executor, use @handler for typed message
processing, and forward results with ctx.send_message() or ctx.yield_output().
"""

from agent_framework import (
    Executor,
    WorkflowContext,
    executor,
    handler,
)
from typing_extensions import Never


class UpperCaseExecutor(Executor):
    """Converts incoming text to uppercase and forwards it downstream.

    This is the simplest form of a class-based executor. It receives a
    ``str`` message, transforms it, and sends the result to the next
    node in the graph via ``ctx.send_message()``.

    Args:
        id: Unique identifier for this executor node.

    Example:
        >>> upper = UpperCaseExecutor(id="upper")
        # Wire into a workflow with WorkflowBuilder
    """

    def __init__(self, id: str = "upper_case") -> None:
        super().__init__(id=id)

    @handler
    async def to_upper_case(self, text: str, ctx: WorkflowContext[str]) -> None:
        """Convert text to uppercase and forward to the next node."""
        result = text.upper()
        await ctx.send_message(result)


@executor(id="reverse_text")
async def reverse_text(text: str, ctx: WorkflowContext[Never, str]) -> None:
    """Reverse a string and yield it as the final workflow output.

    This function-based executor demonstrates the ``@executor`` decorator pattern.
    It uses ``WorkflowContext[Never, str]`` to indicate it does not send messages
    to downstream nodes (Never) but does yield workflow output (str).

    Args:
        text: Input string to reverse.
        ctx: Workflow context for yielding output.
    """
    result = text[::-1]
    await ctx.yield_output(result)
