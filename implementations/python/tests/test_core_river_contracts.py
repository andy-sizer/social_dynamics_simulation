"""Canonical river modules and legacy facade identity tests."""

# ruff: noqa: I001

import river_catchment_delineation as legacy_catchments
import river_channel_response as legacy_channel
import river_network_integration as legacy_integration
import river_reach_network as legacy_network
from social_dynamics_simulation.geography.rivers import (
    catchment_delineation as canonical_catchments,
)
import social_dynamics_simulation.geography.rivers.channel_response as canonical_channel
from social_dynamics_simulation.geography.rivers import (
    network_integration as canonical_integration,
)
import social_dynamics_simulation.geography.rivers.reach_network as canonical_network


def test_legacy_river_facades_reexport_canonical_objects():
    for name in (
        "RiverReachGeometry",
        "RiverReachState",
        "RiverReachStepResult",
        "advance_river_reach",
    ):
        assert getattr(legacy_channel, name) is getattr(canonical_channel, name)

    for name in (
        "CatchmentRunoff",
        "RiverNetworkRoutingResult",
        "RiverReachLink",
        "route_river_network",
    ):
        assert getattr(legacy_network, name) is getattr(canonical_network, name)

    for name in (
        "Cell",
        "CatchmentRunoff",
        "RasterLayer",
        "RiverCatchmentDelineationResult",
        "delineate_river_catchments",
    ):
        assert getattr(legacy_catchments, name) is getattr(canonical_catchments, name)

    for name in (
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
    ):
        assert getattr(legacy_integration, name) is getattr(canonical_integration, name)
