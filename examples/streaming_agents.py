#!/usr/bin/env python3
"""Example: Streaming agent output from a workflow.

Demonstrates how to use workflow.run(stream=True) to receive real-time
WorkflowEvent objects as agents produce tokens. This is the standard
pattern for building responsive UIs on top of graph-based workflows.

Usage:
    python examples/streaming_agents.py

Prerequisites:
    - Azure OpenAI or OpenAI credentials configured via environment variables.
    - Set LLM_PROVIDER=openai if using OpenAI instead of Azure.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_framework import AgentResponseUpdate, Message, WorkflowBuilder

from src.utils.client_factory import create_chat_client


async def main() -> None:
    client = create_chat_client()

    writer = client.as_agent(
        instructions="You are an excellent content writer. Create concise, engaging copy.",
        name="writer",
    )
    reviewer = client.as_agent(
        instructions=(
            "You are a content reviewer. Provide brief, actionable feedback."
        ),
        name="reviewer",
    )

    workflow = (
        WorkflowBuilder(start_executor=writer)
        .add_edge(writer, reviewer)
        .build()
    )

    last_author: str | None = None

    async for event in workflow.run(
        Message("user", ["Write a tagline for a new electric SUV."]),
        stream=True,
    ):
        if event.type == "output" and isinstance(event.data, AgentResponseUpdate):
            update = event.data
            author = update.author_name
            if author != last_author:
                if last_author is not None:
                    print()
                print(f"{author}: {update.text}", end="", flush=True)
                last_author = author
            else:
                print(update.text, end="", flush=True)

    if last_author is not None:
        print()


if __name__ == "__main__":
    asyncio.run(main())
