"""Compatibility facade for canonical coastal outlet derivation."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.hydrology.coastal_outlets import (
    derive_ocean_adjacent_outlet_cells,
)

__all__ = ["derive_ocean_adjacent_outlet_cells"]
