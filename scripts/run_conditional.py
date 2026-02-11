#!/usr/bin/env python3
"""Run the conditional routing workflow (spam detection).

Classifies an email as spam or not-spam and routes to the appropriate handler.
The spam detector uses a Pydantic response_format for structured output, and
boolean edge conditions drive the routing decision.

Usage:
    python scripts/run_conditional.py
    python scripts/run_conditional.py --email "Your custom email text here"
    python scripts/run_conditional.py --help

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

from agent_framework import AgentExecutorRequest, Message
from src.workflows.conditional_workflow import build_conditional_workflow

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

SAMPLE_EMAIL = """\
Subject: Team Meeting Follow-up - Action Items

Hi Sarah,

I wanted to follow up on our team meeting this morning and share the action items:

1. Update the project timeline by Friday
2. Schedule client presentation for next week
3. Review the budget allocation for Q4

Please let me know if you have any questions.

Best regards,
Alex Johnson
Project Manager
Tech Solutions Inc.
"""


async def main(email_text: str) -> None:
    logger.info("Building conditional routing workflow...")
    workflow = build_conditional_workflow()

    request = AgentExecutorRequest(
        messages=[Message("user", text=email_text)],
        should_respond=True,
    )

    logger.info("Running workflow...")
    events = await workflow.run(request)

    outputs = events.get_outputs()
    print("\n--- Workflow Output ---")
    for output in outputs:
        print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--email",
        type=str,
        default=SAMPLE_EMAIL,
        help="Email text to classify and process",
    )
    args = parser.parse_args()
    asyncio.run(main(args.email))
