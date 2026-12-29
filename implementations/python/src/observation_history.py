"""Compatibility facade for canonical core observation history and records."""

# ruff: noqa: I001

from social_dynamics_simulation.core.history.observations import (
    HistoryPage,
    HistoryRecord,
    Observation,
    ObservationHistory,
)
from social_dynamics_simulation.core.observability import (
    EventObservation,
    ProcessObservation,
)

__all__ = [
    "EventObservation",
    "HistoryPage",
    "HistoryRecord",
    "Observation",
    "ObservationHistory",
    "ProcessObservation",
]
