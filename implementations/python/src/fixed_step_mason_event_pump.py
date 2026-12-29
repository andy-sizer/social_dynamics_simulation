"""Compatibility facade for the canonical scheduler adapter."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.adapters.fixed_step_mason_event_pump import (
    EVENT_PUMP_NAME,
    EVENT_PUMP_STAGE,
    EVENT_PUMP_STATE_SCHEMA,
    MasonEventPumpProcess,
    EventProvider,
    CallbackRegistryFactory,
    build_fixed_step_mason_event_process_provider,
    build_fixed_step_mason_event_pump_registration,
)

__all__ = [
    "EVENT_PUMP_NAME",
    "EVENT_PUMP_STAGE",
    "EVENT_PUMP_STATE_SCHEMA",
    "MasonEventPumpProcess",
    "EventProvider",
    "CallbackRegistryFactory",
    "build_fixed_step_mason_event_process_provider",
    "build_fixed_step_mason_event_pump_registration",
]
