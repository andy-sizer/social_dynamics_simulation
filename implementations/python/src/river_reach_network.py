"""Compatibility facade for canonical river reach network routing."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.rivers.reach_network import (
    CatchmentRunoff,
    RiverNetworkRoutingResult,
    RiverReachLink,
    route_river_network,
)

__all__ = [
    "CatchmentRunoff",
    "RiverNetworkRoutingResult",
    "RiverReachLink",
    "route_river_network",
]
