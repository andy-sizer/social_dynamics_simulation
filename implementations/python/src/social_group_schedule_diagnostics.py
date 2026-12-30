"""Compatibility facade for canonical group schedule diagnostics."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.groups.schedule_diagnostics import *

__all__ = [name for name in globals() if not name.startswith("_")]
