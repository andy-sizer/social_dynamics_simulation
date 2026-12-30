"""Compatibility facade for canonical social group models."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.groups.model import *

__all__ = [name for name in globals() if not name.startswith("_")]
