"""Compatibility facade for canonical social affiliation scenarios."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.social.interactions.affiliation_scenarios import *

__all__ = [name for name in globals() if not name.startswith("_")]
