"""Shared validation helpers for all external and public model inputs.

Validation is intentionally side-effect free: reject malformed inputs before
constructing model state or beginning a simulation.
"""

from __future__ import annotations

import math
from numbers import Integral, Real
from typing import Any


def require_integer(name: str, value: Any, *, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ValueError(f"{name} must be an integer")
    result = int(value)
    if result < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    return result


def require_number(
    name: str,
    value: Any,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be a finite number")
    if minimum is not None and result < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    if maximum is not None and result > maximum:
        raise ValueError(f"{name} must be <= {maximum}")
    return result


def validate_config(cfg: Any) -> None:
    """Validate every Config field and cross-field population constraints."""
    from dataclasses import fields, is_dataclass

    if not is_dataclass(cfg) or isinstance(cfg, type):
        raise ValueError("cfg must be a Config instance")
    names = {field.name for field in fields(cfg)}
    expected = {
        "population",
        "households",
        "camps",
        "years",
        "seasons_per_year",
        "runs",
        "resource_abundance",
        "predictability",
        "concentration",
        "mobility",
        "cooperation",
        "sanction_strength",
        "hoarding_threshold",
        "storage_capacity_per_adult",
        "spoilage_rate",
        "skill_variation",
        "cultural_skill_transmission",
        "competitive_effort",
        "annual_mortality",
        "annual_birth_probability",
        "target_population",
        "subsistence_need",
        "seed",
    }
    if names != expected:
        raise ValueError("Config fields do not match the supported model schema")

    for name in (
        "population",
        "households",
        "camps",
        "years",
        "seasons_per_year",
        "runs",
        "target_population",
    ):
        require_integer(name, getattr(cfg, name), minimum=1)
    require_integer("seed", cfg.seed, minimum=0)
    if cfg.households > cfg.population:
        raise ValueError("households cannot exceed population")

    bounded = (
        "predictability",
        "concentration",
        "mobility",
        "cooperation",
        "sanction_strength",
        "spoilage_rate",
        "cultural_skill_transmission",
        "annual_mortality",
        "annual_birth_probability",
    )
    for name in bounded:
        require_number(name, getattr(cfg, name), minimum=0.0, maximum=1.0)

    nonnegative = (
        "resource_abundance",
        "hoarding_threshold",
        "storage_capacity_per_adult",
        "skill_variation",
        "competitive_effort",
    )
    for name in nonnegative:
        require_number(name, getattr(cfg, name), minimum=0.0)
    require_number("subsistence_need", cfg.subsistence_need, minimum=0.0)
