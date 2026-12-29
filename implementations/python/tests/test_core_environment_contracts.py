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
        assert getattr(legacy_environment, name) is getattr(
            canonical_environment, name
        )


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
