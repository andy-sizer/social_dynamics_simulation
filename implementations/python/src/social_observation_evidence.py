"""Compatibility facade for canonical social observation evidence."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.evidence.observation import *

__all__ = [name for name in globals() if not name.startswith("_")]
