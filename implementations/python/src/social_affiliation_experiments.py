"""Compatibility facade for canonical social affiliation experiments."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.interactions.affiliation import *

__all__ = [name for name in globals() if not name.startswith("_")]
