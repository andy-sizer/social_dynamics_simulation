"""Canonical run-history owner and legacy import compatibility tests."""

# ruff: noqa: I001

from run_history import (
    RunHistory as LegacyRunHistory,
    RunHistoryError as LegacyRunHistoryError,
    RunHistoryRecord as LegacyRunHistoryRecord,
    RunHistoryRecorder as LegacyRunHistoryRecorder,
)
from run_history_store import AtomicRunHistoryStore as LegacyAtomicRunHistoryStore
from observation_history import (
    HistoryPage as LegacyHistoryPage,
    HistoryRecord as LegacyHistoryRecord,
    ObservationHistory as LegacyObservationHistory,
)
from social_dynamics_simulation.core.history import (
    AtomicRunHistoryStore,
    HistoryPage,
    HistoryRecord,
    ObservationHistory,
    RunHistory,
    RunHistoryError,
    RunHistoryRecord,
    RunHistoryRecorder,
)


def test_legacy_history_modules_reexport_canonical_objects():
    assert LegacyRunHistory is RunHistory
    assert LegacyRunHistoryError is RunHistoryError
    assert LegacyRunHistoryRecord is RunHistoryRecord
    assert LegacyRunHistoryRecorder is RunHistoryRecorder
    assert LegacyAtomicRunHistoryStore is AtomicRunHistoryStore
    assert LegacyHistoryPage is HistoryPage
    assert LegacyHistoryRecord is HistoryRecord
    assert LegacyObservationHistory is ObservationHistory
