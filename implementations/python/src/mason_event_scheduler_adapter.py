"""Compatibility facade for the canonical scheduler adapter."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.adapters.mason_event_scheduler_adapter import (
    MasonEventSchedulerBackend,
    EventProvider,
    CallbackRegistryFactory,
    build_mason_event_registration,
    build_mason_scheduler_registry,
)

__all__ = [
    "MasonEventSchedulerBackend",
    "EventProvider",
    "CallbackRegistryFactory",
    "build_mason_event_registration",
    "build_mason_scheduler_registry",
]
