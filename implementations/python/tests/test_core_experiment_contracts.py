"""Canonical experiment module and legacy scenario-runner facade tests."""

# ruff: noqa: I001

from terrain_environment_scenario_runner import (
    DeterministicScenarioPlan as LegacyDeterministicScenarioPlan,
    ScenarioFrame as LegacyScenarioFrame,
    ScenarioResult as LegacyScenarioResult,
    run_deterministic_demo_scenario as legacy_run_deterministic_demo_scenario,
)
from social_dynamics_simulation.experiments.terrain_environment_scenario_runner import (
    DeterministicScenarioPlan,
    ScenarioFrame,
    ScenarioResult,
    run_deterministic_demo_scenario,
)


def test_legacy_scenario_runner_facade_reexports_canonical_objects():
    assert LegacyDeterministicScenarioPlan is DeterministicScenarioPlan
    assert LegacyScenarioFrame is ScenarioFrame
    assert LegacyScenarioResult is ScenarioResult
    assert legacy_run_deterministic_demo_scenario is run_deterministic_demo_scenario
