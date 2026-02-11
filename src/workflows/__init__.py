"""Pre-built workflow graph factories.

Each factory function returns a ready-to-run Workflow instance with all
executors and edges wired up. This keeps workflow topology definitions
separate from the scripts that execute them.
"""

from .linear_workflow import build_linear_workflow
from .conditional_workflow import build_conditional_workflow
from .fan_out_fan_in_workflow import build_fan_out_fan_in_workflow
from .hitl_workflow import build_hitl_workflow

__all__ = [
    "build_linear_workflow",
    "build_conditional_workflow",
    "build_fan_out_fan_in_workflow",
    "build_hitl_workflow",
]
