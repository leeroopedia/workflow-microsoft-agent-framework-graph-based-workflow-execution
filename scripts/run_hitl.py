#!/usr/bin/env python3
"""Run the human-in-the-loop interactive workflow.

Creates a feedback loop between an AI agent and a human operator. The agent
responds, the workflow pauses for human input, and the feedback is routed
back to the agent. Type 'done' (or your configured keyword) to finish.

Usage:
    python scripts/run_hitl.py
    python scripts/run_hitl.py --prompt "Help me brainstorm ideas for a mobile app"
    python scripts/run_hitl.py --done-keyword "stop"
    python scripts/run_hitl.py --help

Prerequisites:
    - Azure OpenAI or OpenAI credentials configured via environment variables.
    - Set LLM_PROVIDER=openai if using OpenAI instead of Azure.
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.event_processor import collect_hitl_responses
from src.workflows.hitl_workflow import build_hitl_workflow

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def main(prompt: str, done_keyword: str) -> None:
    logger.info("Building human-in-the-loop workflow...")
    workflow = build_hitl_workflow(done_keyword=done_keyword)

    logger.info("Starting interactive session (type '%s' to finish)...", done_keyword)
    stream = workflow.run(prompt, stream=True)

    pending_responses = await collect_hitl_responses(stream)
    while pending_responses is not None:
        stream = workflow.run(stream=True, responses=pending_responses)
        pending_responses = await collect_hitl_responses(stream)

    logger.info("Workflow completed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default="Hello! I'd like your help brainstorming ideas for a weekend project.",
        help="Starting prompt for the conversation",
    )
    parser.add_argument(
        "--done-keyword",
        type=str,
        default="done",
        help="Keyword the human types to end the interaction (default: 'done')",
    )
    args = parser.parse_args()
    asyncio.run(main(args.prompt, args.done_keyword))
