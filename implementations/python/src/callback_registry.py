"""Compatibility facade for canonical scheduler callback registry."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.callback_registry import (
    CallbackBinding,
    CallbackRegistry,
    CallbackRegistryError,
)

__all__ = ["CallbackBinding", "CallbackRegistry", "CallbackRegistryError"]
