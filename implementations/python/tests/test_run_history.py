"""Tests for append-only logical run history across scheduler segments."""

import json

import pytest

from social_dynamics_simulation.core.history.records import RunHistory, RunHistoryError


def test_history_spans_multiple_scheduler_segments_without_changing_run_id():
    history = RunHistory("run-1")
    history.start_segment("fixed_step", 0)
    history.record_model_event(1, "birth", {"individual_id": "i-1"})
    history.record_switch_attempt(2, "fixed_step", "mason_event", "switched")
    history.end_segment("fixed_step", 2, "scheduler_switch")
    history.start_segment("mason_event", 2)
    history.record_observation(3, "population", {"size": 12})
    history.end_segment("mason_event", 5, "run_completed")

    assert history.run_id == "run-1"
    assert [record.sequence for record in history.records] == list(range(7))
    assert [record.kind for record in history.records] == [
        "segment_started",
        "model_event",
        "switch_attempt",
        "segment_ended",
        "segment_started",
        "observation",
        "segment_ended",
    ]
    assert history.active_scheduler is None


def test_history_can_be_exported_and_restored_with_identity_and_order():
    history = RunHistory("run-1")
    history.start_segment("fixed_step", 0)
    history.record_model_event(2, "resource_transfer", {"amount": 4})
    history.record_switch_attempt(3, "fixed_step", "engine_hybrid", "switched")
    history.end_segment("fixed_step", 3, "scheduler_switch")
    history.start_segment("engine_hybrid", 3)
    restored = RunHistory.from_json(history.to_json())
    assert restored.run_id == history.run_id
    assert [r.to_record() for r in restored.records] == [
        r.to_record() for r in history.records
    ]
    assert restored.active_scheduler == "engine_hybrid"


def test_history_rejects_tick_regression_and_invalid_segment_transitions():
    history = RunHistory("run-1")
    history.start_segment("fixed_step", 0)
    with pytest.raises(RunHistoryError, match="non-decreasing"):
        history.record_model_event(-1, "birth", {})
    with pytest.raises(RunHistoryError, match="already active"):
        history.start_segment("mason_event", 1)
    with pytest.raises(RunHistoryError, match="active scheduler"):
        history.end_segment("mason_event", 1, "switch")


def test_history_rejects_non_json_data():
    history = RunHistory("run-1")
    history.start_segment("fixed_step", 0)
    with pytest.raises(RunHistoryError, match="finite JSON"):
        history.record_model_event(1, "bad", {"value": object()})


def test_history_integrity_detects_payload_tampering():
    history = RunHistory("run-1")
    history.start_segment("fixed_step", 0)
    envelope = json.loads(history.to_json())
    envelope["body"]["records"][0]["payload"]["scheduler_id"] = "mason_event"
    with pytest.raises(RunHistoryError, match="integrity"):
        RunHistory.from_json(json.dumps(envelope))


def test_history_rejects_duplicate_json_keys():
    with pytest.raises(RunHistoryError, match="duplicate"):
        RunHistory.from_json('{"body":{},"body":{},"sha256":"x"}')


def test_history_rejects_mismatched_run_identity_and_sequence():
    history = RunHistory("run-1")
    history.start_segment("fixed_step", 0)
    envelope = json.loads(history.to_json())
    envelope["body"]["records"][0]["run_id"] = "other-run"
    envelope["sha256"] = "invalid"
    with pytest.raises(RunHistoryError, match="integrity"):
        RunHistory.from_json(json.dumps(envelope))
