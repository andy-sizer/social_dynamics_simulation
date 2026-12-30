"""Canonical shared input validation and compatibility facade tests."""

# ruff: noqa: I001

import input_validation as legacy
from social_dynamics_simulation.core.validation import input_validation as canonical


def test_legacy_input_validation_facade_reexports_canonical_objects():
    for name in ("require_integer", "require_number", "validate_config"):
        assert getattr(legacy, name) is getattr(canonical, name)
