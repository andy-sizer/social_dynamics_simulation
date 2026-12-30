"""Compatibility facade for canonical D8 graph comparison."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.hydrology.d8_comparison import (
    D8NetworkComparison,
    compare_d8_downstream_graphs,
)

__all__ = ["D8NetworkComparison", "compare_d8_downstream_graphs"]
