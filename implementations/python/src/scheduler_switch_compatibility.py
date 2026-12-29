"""Compatibility facade for canonical scheduler switch compatibility contracts."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.compatibility import (
    STATUSES,
    CompatibilityEntry,
    CompatibilityMatrixError,
    SwitchCompatibilityMatrix,
)

__all__ = [
    "STATUSES",
    "CompatibilityEntry",
    "CompatibilityMatrixError",
    "SwitchCompatibilityMatrix",
]
