"""Compatibility facade for canonical Priority-Flood conditioning."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.hydrology.priority_flood import (
    PriorityFloodConditioningResult,
    priority_flood_condition_d8,
)

__all__ = ["PriorityFloodConditioningResult", "priority_flood_condition_d8"]
