"""Compatibility facade for canonical in-memory geography contracts."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.geography.world import (
    Cell,
    GeographicFeature,
    GridSpec,
    RasterLayer,
    RasterValues,
    World,
    build_demo_river_floodplain_world,
    build_demo_world,
)

__all__ = [
    "Cell",
    "GeographicFeature",
    "GeographicSourceMetadata",
    "GeographicTransformation",
    "GridSpec",
    "RasterLayer",
    "RasterValues",
    "World",
    "build_demo_river_floodplain_world",
    "build_demo_world",
]
