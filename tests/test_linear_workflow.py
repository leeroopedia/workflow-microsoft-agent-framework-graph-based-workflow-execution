"""Tests for the linear text-transformation workflow.

These tests validate the local executor logic without requiring any
LLM credentials or network access.
"""

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.workflows.linear_workflow import build_linear_workflow


@pytest.mark.asyncio
async def test_linear_workflow_uppercases_and_reverses():
    """The linear workflow should uppercase the input then reverse it."""
    workflow = build_linear_workflow()
    events = await workflow.run("hello")
    outputs = events.get_outputs()

    assert len(outputs) == 1
    assert outputs[0] == "OLLEH"


@pytest.mark.asyncio
async def test_linear_workflow_empty_string():
    """An empty input should produce an empty output."""
    workflow = build_linear_workflow()
    events = await workflow.run("")
    outputs = events.get_outputs()

    assert len(outputs) == 1
    assert outputs[0] == ""


@pytest.mark.asyncio
async def test_linear_workflow_preserves_spaces():
    """Spaces should be preserved through uppercase + reverse."""
    workflow = build_linear_workflow()
    events = await workflow.run("a b")
    outputs = events.get_outputs()

    assert len(outputs) == 1
    assert outputs[0] == "B A"
