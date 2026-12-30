"""Compatibility facade for canonical portable MASON scheduler."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.engines.portable_mason_scheduler import (
    PortableMasonEventScheduler,
)

__all__ = ["PortableMasonEventScheduler"]
