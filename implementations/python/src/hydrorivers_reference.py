"""Compatibility facade for the canonical HydroRIVERS reference adapter."""

# ruff: noqa: I001

from social_dynamics_simulation.data.hydrorivers.reference import (
    Cell,
    GeographicFeature,
    GeographicSourceMetadata,
    GridSpec,
    HydroRiversD8Comparison,
    HydroRiversGridImport,
    HydroRiversReach,
    MappedHydroRiversReach,
    compare_hydrorivers_with_d8_candidates,
    map_hydrorivers_reaches_to_grid,
)

__all__ = [
    "Cell",
    "GeographicFeature",
    "GeographicSourceMetadata",
    "GridSpec",
    "HydroRiversD8Comparison",
    "HydroRiversGridImport",
    "HydroRiversReach",
    "MappedHydroRiversReach",
    "compare_hydrorivers_with_d8_candidates",
    "map_hydrorivers_reaches_to_grid",
]
