"""Compatibility facade for canonical core observation history."""

# ruff: noqa: I001

from social_dynamics_simulation.core.history.observations import (
    HistoryPage,
    HistoryRecord,
    Observation,
    ObservationHistory,
)

__all__ = ["HistoryPage", "HistoryRecord", "Observation", "ObservationHistory"]
