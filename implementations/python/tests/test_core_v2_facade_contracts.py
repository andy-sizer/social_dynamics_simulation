"""Frozen V2 implementations are available only through the canonical package."""

from social_dynamics_simulation.legacy.v2 import (
    sensitivity_runner,
    social_dynamics,
    targeted_interactions,
)


def test_frozen_v2_modules_are_importable_from_canonical_namespace():
    assert callable(social_dynamics.main)
    assert callable(sensitivity_runner.main)
    assert callable(targeted_interactions.main)
