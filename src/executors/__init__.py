"""Custom executor definitions for graph-based workflows.

This module provides reusable executor building blocks:
- UpperCaseExecutor: Simple text transformation executor
- DispatchExecutor: Fans out input to multiple downstream agent executors
- AggregatorExecutor: Fans in responses from parallel agent branches
- TurnManagerExecutor: Coordinates human-in-the-loop interaction turns
"""

from .text_transforms import UpperCaseExecutor
from .dispatcher import DispatchExecutor
from .aggregator import AggregatorExecutor
from .turn_manager import TurnManagerExecutor

__all__ = [
    "UpperCaseExecutor",
    "DispatchExecutor",
    "AggregatorExecutor",
    "TurnManagerExecutor",
]
