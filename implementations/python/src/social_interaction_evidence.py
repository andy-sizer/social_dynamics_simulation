"""Compatibility facade for canonical social interaction evidence."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.evidence.interaction import *

__all__ = [name for name in globals() if not name.startswith("_")]
