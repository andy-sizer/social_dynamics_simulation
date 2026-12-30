"""Canonical V3 configuration owner and legacy facade identity tests."""

# ruff: noqa: I001

import v3_config as legacy
from social_dynamics_simulation.core.configuration import v3 as canonical


def test_legacy_v3_configuration_facade_reexports_canonical_objects():
    for name in (
        "V3ModelConfig",
        "V3RuntimeConfig",
        "V3RunConfig",
        "ValidationIssue",
        "ValidationReport",
        "V3ValueValidationError",
        "V3ConfigValidationError",
        "validate_v3_config",
        "parse_v3_config",
        "canonical_config_json",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)
