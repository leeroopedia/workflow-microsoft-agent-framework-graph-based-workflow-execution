#!/usr/bin/env python3
"""Example: Creating a custom class-based executor.

Demonstrates how to subclass Executor, use @handler for typed message
processing, and wire custom executors into a workflow graph.

This example does NOT require LLM credentials.

Usage:
    python examples/custom_executor.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_framework import (
    Executor,
    WorkflowBuilder,
    WorkflowContext,
    handler,
)
from typing_extensions import Never


class WordCounter(Executor):
    """Counts words in the input text and sends the count downstream."""

    def __init__(self) -> None:
        super().__init__(id="word_counter")

    @handler
    async def count(self, text: str, ctx: WorkflowContext[int]) -> None:
        word_count = len(text.split())
        await ctx.send_message(word_count)


class FormatResult(Executor):
    """Formats a word count as a human-readable string and yields it as output."""

    def __init__(self) -> None:
        super().__init__(id="format_result")

    @handler
    async def format(self, count: int, ctx: WorkflowContext[Never, str]) -> None:
        await ctx.yield_output(f"The text contains {count} words.")


async def main() -> None:
    counter = WordCounter()
    formatter = FormatResult()

    workflow = (
        WorkflowBuilder(start_executor=counter)
        .add_edge(counter, formatter)
        .build()
    )

    events = await workflow.run("The quick brown fox jumps over the lazy dog")
    outputs = events.get_outputs()
    for output in outputs:
        print(output)
    # Output: The text contains 9 words.


if __name__ == "__main__":
    asyncio.run(main())
