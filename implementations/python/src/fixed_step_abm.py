"""Compatibility facade for canonical fixed-step ABM engine."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.engines.fixed_step_abm import (
    FixedStepABM,
    StepContext,
    StepProcess,
)

__all__ = ["FixedStepABM", "StepContext", "StepProcess"]
