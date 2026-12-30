"""Compatibility facade for canonical channel/floodplain exchange contracts."""

# ruff: noqa: I001

from social_dynamics_simulation.environment.water.floodplain_exchange import (
    ChannelFloodplainPartition,
    FloodplainStepResult,
    RasterLayer,
    RiverReachGeometry,
    RiverReachState,
    advance_floodplain_storage,
    bankfull_storage_volume_m3,
    partition_channel_overbank,
)

__all__ = [
    "ChannelFloodplainPartition",
    "FloodplainStepResult",
    "RasterLayer",
    "RiverReachGeometry",
    "RiverReachState",
    "advance_floodplain_storage",
    "bankfull_storage_volume_m3",
    "partition_channel_overbank",
]
