"""Compatibility facade for canonical event scheduler engine."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.engines.event_scheduler import (
    EventHandle,
    EventScheduler,
)

__all__ = ["EventHandle", "EventScheduler"]
