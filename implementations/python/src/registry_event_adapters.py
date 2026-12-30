"""Compatibility facade for canonical registry event adapters."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.application.registry_event_adapters import *

__all__ = [name for name in globals() if not name.startswith("_")]
