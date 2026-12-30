"""Compatibility facade for canonical V3 configuration contracts."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.core.configuration.v3 import *

__all__ = [name for name in globals() if not name.startswith("_")]
