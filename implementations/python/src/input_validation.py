"""Compatibility facade for canonical shared input validation."""

# ruff: noqa: I001

from social_dynamics_simulation.core.validation.input_validation import (
    require_integer,
    require_number,
    validate_config,
)

__all__ = ["require_integer", "require_number", "validate_config"]
