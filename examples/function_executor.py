#!/usr/bin/env python3
"""Example: Creating a function-based executor with @executor decorator.

Demonstrates the lightweight alternative to subclassing Executor. Standalone
async functions decorated with @executor can be wired into workflows just
like class-based executors.

This example does NOT require LLM credentials.

Usage:
    python examples/function_executor.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_framework import (
    WorkflowBuilder,
    WorkflowContext,
    executor,
)
from typing_extensions import Never


@executor(id="exclaim")
async def add_exclamation(text: str, ctx: WorkflowContext[str]) -> None:
    """Add exclamation marks to the input text."""
    await ctx.send_message(f"{text}!!!")


@executor(id="whisper")
async def make_lowercase(text: str, ctx: WorkflowContext[Never, str]) -> None:
    """Convert text to lowercase and yield as workflow output."""
    await ctx.yield_output(text.lower())


async def main() -> None:
    workflow = (
        WorkflowBuilder(start_executor=add_exclamation)
        .add_edge(add_exclamation, make_lowercase)
        .build()
    )

    events = await workflow.run("Hello World")
    outputs = events.get_outputs()
    for output in outputs:
        print(output)
    # Output: hello world!!!


if __name__ == "__main__":
    asyncio.run(main())
