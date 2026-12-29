"""Compatibility facade for canonical river catchment delineation."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.rivers.catchment_delineation import (
    Cell,
    CatchmentRunoff,
    RasterLayer,
    RiverCatchmentDelineationResult,
    delineate_river_catchments,
)

__all__ = [
    "Cell",
    "CatchmentRunoff",
    "RasterLayer",
    "RiverCatchmentDelineationResult",
    "delineate_river_catchments",
]
