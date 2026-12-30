"""Compatibility facade for canonical relationship episode models."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.relationships.episodes import *

__all__ = [name for name in globals() if not name.startswith("_")]
