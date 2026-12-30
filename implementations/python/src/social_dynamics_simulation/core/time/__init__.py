"""Canonical V3 public time contract.

Public model time is a non-negative integer tick. Every V3 time interval is
half-open [start, end): start is included and end is excluded. A point event
at tick T belongs to an interval beginning at T, never one ending at T.
"""

from __future__ import annotations


def validate_tick(value: object, label: str = "model time") -> int:
    """Return a non-negative integer tick; reject bools and fractional values."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} must be a non-negative integer tick")
    return value
