"""Compatibility facade for canonical core run-history records."""

# ruff: noqa: I001

from social_dynamics_simulation.core.history.records import (
    RUN_HISTORY_SCHEMA_VERSION,
    RunHistory,
    RunHistoryError,
    RunHistoryRecord,
    RunHistoryRecorder,
)

__all__ = [
    "RUN_HISTORY_SCHEMA_VERSION",
    "RunHistory",
    "RunHistoryError",
    "RunHistoryRecord",
    "RunHistoryRecorder",
]
