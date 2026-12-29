"""Compatibility facade for canonical D8 terrain validation."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.hydrology.d8_validation import (
    Cell,
    D8ContributingAreaResult,
    GridSpec,
    RasterLayer,
    derive_d8_channel_candidates,
    derive_d8_downstream_cells,
)

__all__ = [
    "Cell",
    "D8ContributingAreaResult",
    "GridSpec",
    "RasterLayer",
    "derive_d8_channel_candidates",
    "derive_d8_downstream_cells",
]
