"""Compatibility facade for canonical core run-history persistence."""

# ruff: noqa: I001

from social_dynamics_simulation.core.history.store import AtomicRunHistoryStore

__all__ = ["AtomicRunHistoryStore"]
