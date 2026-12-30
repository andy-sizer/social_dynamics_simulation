"""Canonical scheduler experiment owners and legacy facade identity tests."""

# ruff: noqa: I001

import scheduler_adapters as legacy_scenarios
import scheduler_experiment as legacy_contracts
from social_dynamics_simulation.experiments.scheduling import (
    contracts as canonical_contracts,
    scenarios as canonical_scenarios,
)


def test_legacy_scheduler_contracts_facade_reexports_canonical_objects():
    for name in (
        "Capability",
        "SchedulerProfile",
        "ScenarioDefinition",
        "TraceRecord",
        "TraceRecorder",
        "Applicability",
    ):
        assert getattr(legacy_contracts, name) is getattr(canonical_contracts, name)


def test_legacy_scheduler_scenarios_facade_reexports_canonical_objects():
    for name in (
        "ScenarioRun",
        "run_same_time_ordering",
        "expected_same_time_ordering_trace",
    ):
        assert getattr(legacy_scenarios, name) is getattr(canonical_scenarios, name)
