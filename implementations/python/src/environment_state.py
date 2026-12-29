"""Compatibility facade for canonical environmental state and water balance."""

# ruff: noqa: I001

from social_dynamics_simulation.environment.state import (
    EnvironmentalState,
    RasterLayer,
    WaterStepResult,
    advance_water_step,
)

__all__ = [
    "EnvironmentalState",
    "RasterLayer",
    "WaterStepResult",
    "advance_water_step",
]
