"""Compatibility facade for canonical scheduler experiment scenarios."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.experiments.scheduling.scenarios import *

__all__ = [name for name in globals() if not name.startswith("_")]
