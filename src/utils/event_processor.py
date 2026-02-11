"""Helpers for processing workflow event streams.

These utilities handle common patterns when consuming ``WorkflowEvent`` objects
from a streaming workflow run: printing incremental agent output, logging
executor lifecycle events, and collecting human-in-the-loop responses.
"""

import logging
from collections.abc import AsyncIterable
from typing import Any

from agent_framework import AgentResponseUpdate, WorkflowEvent

from src.executors.turn_manager import HumanFeedbackRequest

logger = logging.getLogger(__name__)


async def print_streaming_events(stream: AsyncIterable[WorkflowEvent]) -> None:
    """Consume a workflow event stream and print agent output to stdout.

    Handles ``output`` events containing ``AgentResponseUpdate`` for incremental
    text display, and logs ``executor_invoked`` / ``executor_completed`` events
    for observability.

    Args:
        stream: An async iterable of WorkflowEvent objects.
    """
    last_author: str | None = None

    async for event in stream:
        if event.type == "executor_invoked":
            logger.info("Executor invoked: %s", event.executor_id)

        elif event.type == "executor_completed":
            logger.info("Executor completed: %s", event.executor_id)

        elif event.type == "output":
            if isinstance(event.data, AgentResponseUpdate):
                update = event.data
                author = update.author_name
                if author != last_author:
                    if last_author is not None:
                        print()
                    print(f"{author}: {update.text}", end="", flush=True)
                    last_author = author
                else:
                    print(update.text, end="", flush=True)
            else:
                print(f"\n{event.executor_id}: {event.data}")

    if last_author is not None:
        print()  # Final newline


async def collect_hitl_responses(
    stream: AsyncIterable[WorkflowEvent],
) -> dict[str, Any] | None:
    """Consume a workflow event stream and interactively collect human responses.

    Prints incremental agent output and, when a ``request_info`` event with a
    ``HumanFeedbackRequest`` payload is encountered, prompts the user for input.

    Args:
        stream: An async iterable of WorkflowEvent objects.

    Returns:
        A dict mapping request IDs to user responses, or ``None`` if no
        requests were made or the user chose to exit.
    """
    last_response_id: str | None = None
    requests: list[tuple[str, HumanFeedbackRequest]] = []

    async for event in stream:
        if event.type == "request_info" and isinstance(event.data, HumanFeedbackRequest):
            requests.append((event.request_id, event.data))

        elif event.type == "output":
            if isinstance(event.data, AgentResponseUpdate):
                update = event.data
                response_id = update.response_id
                if response_id != last_response_id:
                    if last_response_id is not None:
                        print()
                    print(f"{update.author_name}: {update.text}", end="", flush=True)
                    last_response_id = response_id
                else:
                    print(update.text, end="", flush=True)
            else:
                print(f"\n{event.executor_id}: {event.data}")

    if not requests:
        return None

    responses: dict[str, str] = {}
    for request_id, request in requests:
        print(f"\n{request.prompt}")
        answer = input("> ").strip()
        if answer.lower() == "exit":
            print("Exiting workflow.")
            return None
        responses[request_id] = answer

    return responses
