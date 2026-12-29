"""Compatibility facade for the canonical V3 scheduling runtime."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.runtime import (
    AdvanceResult,
    RunConfig,
    RunContext,
    RunManifest,
    RunSnapshot,
    RuntimeErrorCode,
    RuntimeLifecycleError,
    SchedulerBackend,
    SchedulerInfo,
    SchedulerRegistration,
    SchedulerRegistry,
    SchedulerRuntime,
    SchedulerSwitchResult,
)

__all__ = [
    "AdvanceResult",
    "RunConfig",
    "RunContext",
    "RunManifest",
    "RunSnapshot",
    "RuntimeErrorCode",
    "RuntimeLifecycleError",
    "SchedulerBackend",
    "SchedulerInfo",
    "SchedulerRegistration",
    "SchedulerRegistry",
    "SchedulerRuntime",
    "SchedulerSwitchResult",
]
