#!/usr/bin/env python3
"""Run the fan-out / fan-in parallel analysis workflow.

Dispatches a prompt to three domain-expert agents (researcher, marketer, legal)
in parallel, then aggregates their responses into a consolidated report.

Usage:
    python scripts/run_fan_out_fan_in.py
    python scripts/run_fan_out_fan_in.py --prompt "Launching a new SaaS product for SMBs"
    python scripts/run_fan_out_fan_in.py --help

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

from src.utils.event_processor import print_streaming_events
from src.workflows.fan_out_fan_in_workflow import build_fan_out_fan_in_workflow

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def main(prompt: str) -> None:
    logger.info("Building fan-out / fan-in workflow...")
    workflow = build_fan_out_fan_in_workflow()

    logger.info("Running workflow with streaming...")
    stream = workflow.run(prompt, stream=True)
    await print_streaming_events(stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default="We are launching a new budget-friendly electric bike for urban commuters.",
        help="Prompt to analyze from multiple expert perspectives",
    )
    args = parser.parse_args()
    asyncio.run(main(args.prompt))
