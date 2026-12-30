"""Frozen V2 implementations remain canonical behind stable import facades."""

# ruff: noqa: I001

import sensitivity_runner as legacy_sensitivity
import social_dynamics as legacy_model
import targeted_interactions as legacy_targeted
from social_dynamics_simulation.legacy.v2 import (
    sensitivity_runner as canonical_sensitivity,
    social_dynamics as canonical_model,
    targeted_interactions as canonical_targeted,
)


def test_v2_model_facade_reexports_canonical_objects():
    for name in ("Config", "Population", "run_one", "run_experiment", "main"):
        assert getattr(legacy_model, name) is getattr(canonical_model, name)


def test_v2_sensitivity_facade_reexports_canonical_objects():
    for name in ("FACTORS", "METRICS", "orthogonal_array", "validate_design", "main"):
        assert getattr(legacy_sensitivity, name) is getattr(canonical_sensitivity, name)


def test_v2_targeted_interaction_facade_reexports_canonical_objects():
    for name in ("PAIRS", "BACKGROUNDS", "atomic_json", "cfg_for", "main"):
        assert getattr(legacy_targeted, name) is getattr(canonical_targeted, name)
