"""Tests for checkpoint envelopes, strict validation and atomic storage."""

import json

import pytest

from checkpointing import (
    CHECKPOINT_SCHEMA_VERSION,
    CheckpointEnvelope,
    CheckpointError,
    LocalFileCheckpointStore,
    new_checkpoint_id,
)


def payload(checkpoint_id=None):
    return {
        "schema_version": CHECKPOINT_SCHEMA_VERSION,
        "checkpoint_id": checkpoint_id or new_checkpoint_id(),
        "run_id": "run-123",
        "revision": 8,
        "tick": 42,
        "scheduler": {
            "id": "fixed_step",
            "implementation_version": "1",
            "state_schema_version": "fixed-step-state-v1",
            "state": {"tick": 42, "processes": []},
        },
        "model": {
            "id": "test-model",
            "version": "1",
            "state_schema_version": "test-model-state-v1",
            "state": {"population": 12},
        },
        "config": {
            "scheduler_id": "fixed_step",
            "options": {},
            "rng_seed": "123",
            "rng_seed_source": "caller",
            "source_config_fingerprint": None,
        },
        "manifest": {"run_id": "run-123", "rng": {"algorithm_id": "philox4x64"}},
        "rng_snapshot": {"schema_version": "sds-rng-snapshot-v1", "streams": []},
        "producer_cursors": {},
        "external_inputs": {},
    }


def test_envelope_round_trip_is_canonical_and_detached():
    source = payload()
    envelope = CheckpointEnvelope.create(source)
    source["model"]["state"]["population"] = 999

    restored = CheckpointEnvelope.from_bytes(envelope.to_bytes())
    assert restored == envelope
    assert restored.payload["model"]["state"]["population"] == 12
    assert restored.to_bytes() == envelope.to_bytes()


def test_payload_property_returns_a_fresh_copy():
    envelope = CheckpointEnvelope.create(payload())
    first = envelope.payload
    first["model"]["state"]["population"] = -1
    assert envelope.payload["model"]["state"]["population"] == 12


def test_digest_mismatch_is_rejected():
    envelope = CheckpointEnvelope.create(payload())
    outer = json.loads(envelope.to_bytes())
    outer["payload"]["tick"] = 43
    with pytest.raises(CheckpointError, match="digest mismatch"):
        CheckpointEnvelope.from_bytes(
            json.dumps(outer, sort_keys=True, separators=(",", ":")).encode("ascii")
        )


def test_duplicate_json_keys_are_rejected():
    encoded = (
        b'{"encoding":"sds-canonical-json-v1",'
        b'"encoding":"sds-canonical-json-v1","payload":{},'
        b'"integrity_sha256":"' + b"0" * 64 + b'"}'
    )
    with pytest.raises(CheckpointError, match="duplicate"):
        CheckpointEnvelope.from_bytes(encoded)


def test_non_finite_json_numbers_are_rejected():
    source = payload()
    source["model"]["state"]["bad"] = float("nan")
    with pytest.raises(CheckpointError, match="canonical JSON"):
        CheckpointEnvelope.create(source)


@pytest.mark.parametrize(
    "mutator",
    [
        lambda item: item.update(schema_version="unknown"),
        lambda item: item.update(revision=True),
        lambda item: item.update(tick=-1),
        lambda item: item.update(run_id=""),
        lambda item: item.update(extra=True),
        lambda item: item.update(model=[]),
    ],
)
def test_invalid_payloads_fail_closed(mutator):
    source = payload()
    mutator(source)
    with pytest.raises(CheckpointError):
        CheckpointEnvelope.create(source)


def test_store_writes_reads_and_lists_atomically(tmp_path):
    source = payload()
    envelope = CheckpointEnvelope.create(source)
    store = LocalFileCheckpointStore(tmp_path)

    path = store.write_atomic(envelope.checkpoint_id, envelope.to_bytes())

    assert path.exists()
    assert store.read(envelope.checkpoint_id) == envelope
    assert store.list() == (envelope.checkpoint_id,)
    assert not list(tmp_path.glob("*.tmp"))



def test_store_does_not_overwrite_an_immutable_checkpoint(tmp_path):
    envelope = CheckpointEnvelope.create(payload())
    store = LocalFileCheckpointStore(tmp_path)
    store.write_atomic(envelope.checkpoint_id, envelope.to_bytes())

    with pytest.raises(CheckpointError, match="cannot be overwritten"):
        store.write_atomic(envelope.checkpoint_id, envelope.to_bytes())


def test_store_rejects_checkpoint_id_path_traversal(tmp_path):
    store = LocalFileCheckpointStore(tmp_path)
    with pytest.raises(CheckpointError, match="invalid checkpoint ID"):
        store.read("../outside")


def test_store_rejects_mismatched_storage_key(tmp_path):
    first = CheckpointEnvelope.create(payload())
    second_id = new_checkpoint_id()
    store = LocalFileCheckpointStore(tmp_path)
    with pytest.raises(CheckpointError, match="does not match storage key"):
        store.write_atomic(second_id, first.to_bytes())


def test_truncated_checkpoint_is_rejected(tmp_path):
    source = payload()
    store = LocalFileCheckpointStore(tmp_path)
    (store.directory / f"{source['checkpoint_id']}.sdsckpt").write_bytes(b'{"partial"')
    with pytest.raises(CheckpointError):
        store.read(source["checkpoint_id"])
