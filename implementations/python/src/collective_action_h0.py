"""Compatibility facade for canonical collective action H0 records."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.collective_action.h0 import *

__all__ = [name for name in globals() if not name.startswith("_")]
