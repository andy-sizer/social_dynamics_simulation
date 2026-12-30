"""Compatibility facade for canonical real-terrain hydrology validation."""

# ruff: noqa: I001

from social_dynamics_simulation.experiments.validation.real_terrain_hydrology import (
    RealTerrainHydrologyResult,
    run_real_terrain_hydrology_validation,
)

__all__ = [
    "RealTerrainHydrologyResult",
    "run_real_terrain_hydrology_validation",
]
