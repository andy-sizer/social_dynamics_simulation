"""Compatibility facade for canonical integrated river network accounting."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.rivers.network_integration import (
    IntegratedRiverAccountingResult,
    RasterLayer,
    RiverCatchmentDelineationResult,
    RiverNetworkContinuationState,
    RiverNetworkIntervalResult,
    RiverReachGeometry,
    RiverReachLink,
    RiverReachState,
    RiverReachStepResult,
    SurfaceRunoffRoutingResult,
    advance_river_network_interval,
    advance_river_reach,
    delineate_river_catchments,
    integrate_river_accounting,
    route_river_network,
    route_surface_runoff,
)

__all__ = [
    "IntegratedRiverAccountingResult",
    "RasterLayer",
    "RiverCatchmentDelineationResult",
    "RiverNetworkContinuationState",
    "RiverNetworkIntervalResult",
    "RiverReachGeometry",
    "RiverReachLink",
    "RiverReachState",
    "RiverReachStepResult",
    "SurfaceRunoffRoutingResult",
    "advance_river_network_interval",
    "advance_river_reach",
    "delineate_river_catchments",
    "integrate_river_accounting",
    "route_river_network",
    "route_surface_runoff",
]
