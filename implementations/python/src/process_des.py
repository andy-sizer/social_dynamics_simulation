"""Compatibility facade for canonical discrete-event process primitives."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.engines.process_des import (
    Environment,
    Event,
    Process,
    Timeout,
)

__all__ = ["Environment", "Event", "Process", "Timeout"]
