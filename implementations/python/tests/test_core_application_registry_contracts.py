"""Canonical application scheduler registry and compatibility facade tests."""

# ruff: noqa: I001

from scheduler_registry_factory import (
    SUPPORTED_SCHEDULER_IDS as LegacySupportedSchedulerIds,
    build_v3_model_scheduler_registry as legacy_build_v3_model_scheduler_registry,
    build_v3_scheduler_registry as legacy_build_v3_scheduler_registry,
)
from social_dynamics_simulation.application.scheduler_registry import (
    SUPPORTED_SCHEDULER_IDS,
    build_v3_model_scheduler_registry,
    build_v3_scheduler_registry,
)


def test_legacy_scheduler_registry_facade_reexports_canonical_objects():
    assert LegacySupportedSchedulerIds is SUPPORTED_SCHEDULER_IDS
    assert legacy_build_v3_model_scheduler_registry is build_v3_model_scheduler_registry
    assert legacy_build_v3_scheduler_registry is build_v3_scheduler_registry
