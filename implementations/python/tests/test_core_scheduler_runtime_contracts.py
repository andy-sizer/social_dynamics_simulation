"""Canonical scheduler runtime owner and legacy facade identity tests."""

# ruff: noqa: I001

from scheduler_runtime import (
    AdvanceResult as LegacyAdvanceResult,
    RunConfig as LegacyRunConfig,
    RunContext as LegacyRunContext,
    RunManifest as LegacyRunManifest,
    RunSnapshot as LegacyRunSnapshot,
    SchedulerBackend as LegacySchedulerBackend,
    SchedulerInfo as LegacySchedulerInfo,
    SchedulerRegistration as LegacySchedulerRegistration,
    SchedulerRegistry as LegacySchedulerRegistry,
    SchedulerRuntime as LegacySchedulerRuntime,
    SchedulerSwitchResult as LegacySchedulerSwitchResult,
    RuntimeErrorCode as LegacyRuntimeErrorCode,
    RuntimeLifecycleError as LegacyRuntimeLifecycleError,
)
from social_dynamics_simulation.scheduling.runtime import (
    AdvanceResult,
    RunConfig,
    RunContext,
    RunManifest,
    RunSnapshot,
    SchedulerBackend,
    SchedulerInfo,
    SchedulerRegistration,
    SchedulerRegistry,
    SchedulerRuntime,
    SchedulerSwitchResult,
    RuntimeErrorCode,
    RuntimeLifecycleError,
)


def test_legacy_scheduler_runtime_facade_reexports_canonical_objects():
    assert LegacyAdvanceResult is AdvanceResult
    assert LegacyRunConfig is RunConfig
    assert LegacyRunContext is RunContext
    assert LegacyRunManifest is RunManifest
    assert LegacyRunSnapshot is RunSnapshot
    assert LegacySchedulerBackend is SchedulerBackend
    assert LegacySchedulerInfo is SchedulerInfo
    assert LegacySchedulerRegistration is SchedulerRegistration
    assert LegacySchedulerRegistry is SchedulerRegistry
    assert LegacySchedulerRuntime is SchedulerRuntime
    assert LegacySchedulerSwitchResult is SchedulerSwitchResult
    assert LegacyRuntimeErrorCode is RuntimeErrorCode
    assert LegacyRuntimeLifecycleError is RuntimeLifecycleError
