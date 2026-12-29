"""Compatibility facade for the canonical terrain environment application."""

# ruff: noqa: I001

from social_dynamics_simulation.application.terrain_environment_simulation import (
    ObservationHistoryRecorder,
    TerrainEnvironmentObservation,
    TerrainEnvironmentRunState,
    TerrainEnvironmentSimulation,
)

__all__ = [
    "ObservationHistoryRecorder",
    "TerrainEnvironmentObservation",
    "TerrainEnvironmentRunState",
    "TerrainEnvironmentSimulation",
]
