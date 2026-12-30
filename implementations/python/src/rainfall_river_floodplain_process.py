"""Compatibility facade for canonical rainfall/river/floodplain coupling."""

# ruff: noqa: I001

from social_dynamics_simulation.environment.water.rainfall_river_floodplain import (
    EnvironmentalStepProcess,
    FloodplainStepResult,
    IntegratedRiverAccountingResult,
    RasterLayer,
    RainfallRiverFloodplainStepProcess,
    RiverNetworkContinuationState,
    RiverReachGeometry,
    RiverReachLink,
    RiverReachState,
    StepContext,
    advance_floodplain_storage,
    integrate_river_accounting,
    partition_channel_overbank,
)

__all__ = [
    "EnvironmentalStepProcess",
    "FloodplainStepResult",
    "IntegratedRiverAccountingResult",
    "RasterLayer",
    "RainfallRiverFloodplainStepProcess",
    "RiverNetworkContinuationState",
    "RiverReachGeometry",
    "RiverReachLink",
    "RiverReachState",
    "StepContext",
    "advance_floodplain_storage",
    "integrate_river_accounting",
    "partition_channel_overbank",
]
