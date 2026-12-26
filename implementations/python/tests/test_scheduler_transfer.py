"""Contract tests for versioned JSON-only scheduler transfer records."""

import json

import pytest

from run_history import RunHistory
from scheduler_transfer import (
    SchedulerTransferEnvelope,
    SchedulerTransferError,
    initial_switch_matrix,
)


def envelope(**changes):
    values = {
        "run_id": "run-1",
        "source_scheduler_id": "fixed_step",
        "target_scheduler_id": "mason_event",
        "operation_revision": 7,
        "model_tick": 12,
        "capability_profile": "basic-discrete-v1",
        "source_adapter_schema": "fixed-step-state-v1",
        "target_adapter_schema": "mason-state-v1",
        "model_state": {"population": 4},
        "scheduler_state": {"pending_events": []},
        "rng_snapshot": '{"schema_version":"rng-v1"}',
        "run_manifest": '{"run_id":"run-1"}',
        "run_history_json": RunHistory("run-1").to_json(),
        "config_fingerprint": "a" * 64,
    }
    values.update(changes)
    return SchedulerTransferEnvelope(**values)


def test_transfer_round_trip_preserves_logical_identity_and_state():
    original = envelope()
    restored = SchedulerTransferEnvelope.from_json(original.to_json())
    assert restored.run_id == "run-1"
    assert restored.source_scheduler_id == "fixed_step"
    assert restored.target_scheduler_id == "mason_event"
    assert restored.model_tick == 12
    assert restored.model_state == {"population": 4}
    assert RunHistory.from_json(restored.run_history_json).run_id == "run-1"


def test_transfer_rejects_same_scheduler_and_invalid_ticks():
    with pytest.raises(SchedulerTransferError, match="must differ"):
        envelope(target_scheduler_id="fixed_step")
    with pytest.raises(SchedulerTransferError, match="model_tick"):
        envelope(model_tick=True)


def test_transfer_rejects_non_json_or_noncanonical_nested_data():
    with pytest.raises(SchedulerTransferError, match="finite JSON"):
        envelope(model_state={"bad": object()})
    with pytest.raises(SchedulerTransferError, match="canonical JSON"):
        envelope(rng_snapshot='{ "schema_version": "rng-v1" }')


def test_transfer_integrity_detects_tampering():
    data = json.loads(envelope().to_json())
    data["body"]["model_state"]["population"] = 5
    with pytest.raises(SchedulerTransferError, match="integrity"):
        SchedulerTransferEnvelope.from_json(json.dumps(data))


def test_transfer_rejects_duplicate_keys_and_unknown_fields():
    with pytest.raises(SchedulerTransferError, match="duplicate"):
        SchedulerTransferEnvelope.from_json('{"body":{},"body":{},"sha256":"x"}')
    data = json.loads(envelope().to_json())
    data["body"]["pickle"] = "forbidden"
    data["sha256"] = "bad"
    with pytest.raises(SchedulerTransferError, match="body fields"):
        SchedulerTransferEnvelope.from_json(json.dumps(data))


def test_initial_compatibility_matrix_has_all_twenty_directed_pairs_unassessed():
    matrix = initial_switch_matrix()
    assert len(matrix) == 20
    assert all(source != target for source, target in matrix)
    assert set(matrix.values()) == {"NOT_ASSESSED"}
