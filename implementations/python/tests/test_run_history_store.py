"""Tests for atomic, append-only run-history persistence."""

import pytest

from social_dynamics_simulation.core.history.records import RunHistory, RunHistoryError
from social_dynamics_simulation.core.history.store import AtomicRunHistoryStore


def test_history_store_round_trip_and_append(tmp_path):
    store = AtomicRunHistoryStore(tmp_path)
    history = RunHistory("run-1")
    history.start_segment("fixed_step", 0)
    first_path = store.save(history)
    history.record_model_event(1, "birth", {"id": "i-1"})
    store.save(history)

    restored = store.load("run-1")
    assert first_path.exists()
    assert [item.to_record() for item in restored.records] == [
        item.to_record() for item in history.records
    ]


def test_history_store_rejects_truncation_or_rewriting(tmp_path):
    store = AtomicRunHistoryStore(tmp_path)
    full = RunHistory("run-1")
    full.start_segment("fixed_step", 0)
    full.record_model_event(1, "birth", {"id": "i-1"})
    store.save(full)

    shorter = RunHistory("run-1")
    shorter.start_segment("fixed_step", 0)
    with pytest.raises(RunHistoryError, match="cannot replace or truncate"):
        store.save(shorter)


def test_history_store_keeps_run_ids_isolated(tmp_path):
    store = AtomicRunHistoryStore(tmp_path)
    first = RunHistory("run-1")
    second = RunHistory("run-2")
    first.start_segment("fixed_step", 0)
    second.start_segment("mason_event", 0)
    first_path = store.save(first)
    second_path = store.save(second)
    assert first_path != second_path
    assert store.load("run-1").active_scheduler == "fixed_step"
    assert store.load("run-2").active_scheduler == "mason_event"


def test_history_store_rejects_non_history_input(tmp_path):
    store = AtomicRunHistoryStore(tmp_path)
    with pytest.raises(TypeError, match="RunHistory"):
        store.save({"run_id": "run-1"})
