"""Compatibility facade for canonical social group diagnostics."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.groups.diagnostics import *

__all__ = [name for name in globals() if not name.startswith("_")]
