"""Compatibility facade for the canonical scheduler adapter."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.adapters.simpy_process_scheduler_adapter import (
    SimPyProcessSchedulerBackend,
    ProcessProvider,
    LogicalProcessRegistryFactory,
    build_simpy_process_registration,
    build_simpy_scheduler_registry,
)

__all__ = [
    "SimPyProcessSchedulerBackend",
    "ProcessProvider",
    "LogicalProcessRegistryFactory",
    "build_simpy_process_registration",
    "build_simpy_scheduler_registry",
]
