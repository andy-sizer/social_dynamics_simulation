"""Unit tests for the shared V3 public-input validation primitives."""

import math

import pytest

from social_dynamics_simulation.core.validation.input_validation import (
    require_integer,
    require_number,
)


@pytest.mark.parametrize("value", [True, 1.5, "2", None])
def test_integer_validator_rejects_non_integer_types(value):
    with pytest.raises(ValueError):
        require_integer("count", value)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), "1", True])
def test_number_validator_rejects_non_finite_or_non_numeric_values(value):
    with pytest.raises(ValueError):
        require_number("amount", value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_number_validator_rejects_all_non_finite_float_values(value):
    with pytest.raises(ValueError):
        require_number("measurement", value)
