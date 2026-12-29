"""Compatibility facade for canonical terrain scenario experiments."""

# ruff: noqa: I001

from social_dynamics_simulation.experiments.terrain_environment_scenario_runner import (
    DeterministicScenarioPlan,
    ScenarioFrame,
    ScenarioResult,
    run_deterministic_demo_scenario,
)

__all__ = [
    "DeterministicScenarioPlan",
    "ScenarioFrame",
    "ScenarioResult",
    "run_deterministic_demo_scenario",
]
