"""Canonical environmental model owners and legacy facade identity tests."""

# ruff: noqa: I001

import environment_state as legacy_environment
import storm_model as legacy_storm
import social_dynamics_simulation.environment.state as canonical_environment
import social_dynamics_simulation.environment.storms.model as canonical_storm
import environment_step_process as legacy_step
import storm_scheduler_events as legacy_storm_events
from social_dynamics_simulation.environment.processes import step as canonical_step
from social_dynamics_simulation.environment.storms import (
    scheduler_events as canonical_storm_events,
)


def test_legacy_environment_state_facade_reexports_canonical_objects():
    for name in (
        "EnvironmentalState",
        "RasterLayer",
        "WaterStepResult",
        "advance_water_step",
    ):
        assert getattr(legacy_environment, name) is getattr(canonical_environment, name)


def test_legacy_storm_facade_reexports_canonical_objects():
    for name in (
        "RasterLayer",
        "StormState",
        "World",
        "advance_storm",
        "rainfall_field",
    ):
        assert getattr(legacy_storm, name) is getattr(canonical_storm, name)


def test_legacy_environment_step_facade_reexports_canonical_objects():
    for name in (
        "EnvironmentalProcessConfig",
        "EnvironmentalState",
        "EnvironmentalStepProcess",
        "RasterLayer",
        "StepContext",
        "StormState",
        "SurfaceRunoffRoutingResult",
        "WaterStepResult",
        "World",
        "advance_storm",
        "advance_water_step",
        "rainfall_field",
        "route_surface_runoff",
    ):
        assert getattr(legacy_step, name) is getattr(canonical_step, name)


def test_legacy_storm_scheduler_facade_reexports_canonical_objects():
    for name in (
        "CallbackRegistry",
        "PortableEventRef",
        "PortableMasonEventScheduler",
        "RunContext",
        "StormAction",
        "StormLifecycleEvent",
        "StormScenarioState",
        "StormState",
        "build_storm_callback_registry",
        "provide_storm_lifecycle_events",
    ):
        assert getattr(legacy_storm_events, name) is getattr(
            canonical_storm_events, name
        )


def test_legacy_floodplain_facades_reexport_canonical_objects():
    import river_floodplain_exchange as legacy_exchange
    import river_floodplain_process as legacy_process
    import rainfall_river_floodplain_process as legacy_coupling
    from social_dynamics_simulation.environment.water import (
        floodplain_exchange as canonical_exchange,
        rainfall_river_floodplain as canonical_coupling,
        river_floodplain as canonical_process,
    )

    for name in (
        "ChannelFloodplainPartition",
        "FloodplainStepResult",
        "RasterLayer",
        "RiverReachGeometry",
        "RiverReachState",
        "advance_floodplain_storage",
        "bankfull_storage_volume_m3",
        "partition_channel_overbank",
    ):
        assert getattr(legacy_exchange, name) is getattr(canonical_exchange, name)

    for name in (
        "FloodplainStepResult",
        "RasterLayer",
        "RiverFloodplainStepProcess",
        "RiverReachGeometry",
        "RiverReachState",
        "StepContext",
        "advance_floodplain_storage",
        "advance_river_reach",
        "partition_channel_overbank",
    ):
        assert getattr(legacy_process, name) is getattr(canonical_process, name)

    for name in (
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
    ):
        assert getattr(legacy_coupling, name) is getattr(canonical_coupling, name)
