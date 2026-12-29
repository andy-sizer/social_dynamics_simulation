"""Canonical environmental model owners and legacy facade identity tests."""

# ruff: noqa: I001

import environment_state as legacy_environment
import storm_model as legacy_storm
import social_dynamics_simulation.environment.state as canonical_environment
import social_dynamics_simulation.environment.storms.model as canonical_storm


def test_legacy_environment_state_facade_reexports_canonical_objects():
    for name in ("EnvironmentalState", "RasterLayer", "WaterStepResult", "advance_water_step"):
        assert getattr(legacy_environment, name) is getattr(canonical_environment, name)


def test_legacy_storm_facade_reexports_canonical_objects():
    for name in ("RasterLayer", "StormState", "World", "advance_storm", "rainfall_field"):
        assert getattr(legacy_storm, name) is getattr(canonical_storm, name)
