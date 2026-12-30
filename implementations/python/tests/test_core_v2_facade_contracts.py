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


def test_v2_model_facade_is_canonical_module():
    assert legacy_model is canonical_model


def test_v2_sensitivity_facade_is_canonical_module():
    assert legacy_sensitivity is canonical_sensitivity


def test_v2_targeted_interaction_facade_is_canonical_module():
    assert legacy_targeted is canonical_targeted
