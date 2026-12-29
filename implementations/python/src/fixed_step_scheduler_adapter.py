"""Compatibility facade for the canonical scheduler adapter."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
    FixedStepSchedulerBackend,
    build_fixed_step_registration,
    build_default_scheduler_registry,
)

__all__ = [
    "FixedStepSchedulerBackend",
    "build_fixed_step_registration",
    "build_default_scheduler_registry",
]
