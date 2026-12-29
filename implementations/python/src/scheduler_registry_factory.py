"""Compatibility facade for canonical application scheduler composition."""

# ruff: noqa: I001

from social_dynamics_simulation.application.scheduler_registry import (
    SUPPORTED_SCHEDULER_IDS,
    build_v3_model_scheduler_registry,
    build_v3_scheduler_registry,
)

__all__ = [
    "SUPPORTED_SCHEDULER_IDS",
    "build_v3_model_scheduler_registry",
    "build_v3_scheduler_registry",
]
