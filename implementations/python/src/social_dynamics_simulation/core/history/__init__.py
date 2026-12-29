"""Canonical append-only run history and persistence contracts."""

from .records import (
    RUN_HISTORY_SCHEMA_VERSION,
    RunHistory,
    RunHistoryError,
    RunHistoryRecord,
    RunHistoryRecorder,
)
from .store import AtomicRunHistoryStore
from .observations import HistoryPage, HistoryRecord, Observation, ObservationHistory

__all__ = [
    "RUN_HISTORY_SCHEMA_VERSION",
    "AtomicRunHistoryStore",
    "RunHistory",
    "RunHistoryError",
    "RunHistoryRecord",
    "RunHistoryRecorder",
    "HistoryPage",
    "HistoryRecord",
    "Observation",
    "ObservationHistory",
]
