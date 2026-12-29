"""Canonical terrain application owner and legacy facade identity tests."""

# ruff: noqa: I001

from terrain_environment_simulation import (
    ObservationHistoryRecorder as LegacyObservationHistoryRecorder,
    TerrainEnvironmentObservation as LegacyTerrainEnvironmentObservation,
    TerrainEnvironmentRunState as LegacyTerrainEnvironmentRunState,
    TerrainEnvironmentSimulation as LegacyTerrainEnvironmentSimulation,
)
from social_dynamics_simulation.application.terrain_environment_simulation import (
    ObservationHistoryRecorder,
    TerrainEnvironmentObservation,
    TerrainEnvironmentRunState,
    TerrainEnvironmentSimulation,
)


def test_legacy_terrain_environment_facade_reexports_canonical_objects():
    assert LegacyObservationHistoryRecorder is ObservationHistoryRecorder
    assert LegacyTerrainEnvironmentObservation is TerrainEnvironmentObservation
    assert LegacyTerrainEnvironmentRunState is TerrainEnvironmentRunState
    assert LegacyTerrainEnvironmentSimulation is TerrainEnvironmentSimulation
