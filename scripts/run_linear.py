#!/usr/bin/env python3
"""Run the linear text-transformation workflow.

This is the simplest example — no LLM or cloud credentials required.
It chains an uppercase executor with a reverse-text executor.

Usage:
    python scripts/run_linear.py
    python scripts/run_linear.py --input "custom text here"
    python scripts/run_linear.py --help
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Ensure project root is on sys.path for src imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.workflows.linear_workflow import build_linear_workflow

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def main(input_text: str) -> None:
    logger.info("Building linear workflow...")
    workflow = build_linear_workflow()

    logger.info("Running workflow with input: %s", input_text)
    events = await workflow.run(input_text)

    outputs = events.get_outputs()
    logger.info("Workflow completed. Final state: %s", events.get_final_state())

    print("\n--- Workflow Output ---")
    for output in outputs:
        print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--input",
        type=str,
        default="hello world",
        help="Input text for the workflow (default: 'hello world')",
    )
    args = parser.parse_args()
    asyncio.run(main(args.input))
