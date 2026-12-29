"""Compatibility facade for canonical storm lifecycle scheduler events."""

# ruff: noqa: I001

from social_dynamics_simulation.environment.storms.scheduler_events import (
    CallbackRegistry,
    PortableEventRef,
    PortableMasonEventScheduler,
    RunContext,
    StormAction,
    StormLifecycleEvent,
    StormScenarioState,
    StormState,
    build_storm_callback_registry,
    provide_storm_lifecycle_events,
)

__all__ = [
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
]
