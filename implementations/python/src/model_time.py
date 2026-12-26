"""Canonical public V3 model-time validation helpers."""

from __future__ import annotations


def validate_tick(value: object, label: str = "model time") -> int:
    """Return a non-negative integer tick; reject bools and fractional values."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} must be a non-negative integer tick")
    return value
