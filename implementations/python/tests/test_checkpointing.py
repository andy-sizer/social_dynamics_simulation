"""Tests for explicit checkpoint envelopes and atomic persistence."""

import hashlib
import json

import pytest

from social_dynamics_simulation.core.persistence.checkpointing import (
    AtomicCheckpointStore,
    CheckpointEnvelope,
    CheckpointError,
    StateCodecRegistry,
)


def sample_checkpoint():
    return CheckpointEnvelope(
        run_id="run-1",
        scheduler_id="fixed_step",
        tick=12,
        config_fingerprint="a" * 64,
        model_state={"population": {"count": 7}, "resources": [1, 2, 3]},
        scheduler_state={"next_tick": 13, "queue": []},
        rng_snapshot='{"schema_version":"sds-rng-snapshot-v1"}',
        run_manifest='{"run_id":"run-1"}',
    )


def test_checkpoint_round_trip_is_canonical():
    checkpoint = sample_checkpoint()
    encoded = checkpoint.to_json()
    restored = CheckpointEnvelope.from_json(encoded)
    assert restored == checkpoint
    assert restored.to_json() == encoded


def test_legacy_v1_checkpoint_remains_readable_without_run_history():
    legacy = CheckpointEnvelope(
        run_id="run-legacy",
        scheduler_id="fixed_step",
        tick=3,
        config_fingerprint="b" * 64,
        model_state={},
        scheduler_state={},
        rng_snapshot="rng",
        run_manifest="manifest",
        schema_version="sds-checkpoint-v1",
    )
    restored = CheckpointEnvelope.from_json(legacy.to_json())
    assert restored == legacy
    assert restored.run_history_json is None


def test_checkpoint_rejects_tampered_body():
    raw = json.loads(sample_checkpoint().to_json())
    raw["checkpoint"]["tick"] = 99
    with pytest.raises(CheckpointError, match="integrity"):
        CheckpointEnvelope.from_json(json.dumps(raw))


def test_checkpoint_rejects_unknown_or_missing_body_fields():
    raw = json.loads(sample_checkpoint().to_json())
    del raw["checkpoint"]["scheduler_state"]
    body = raw["checkpoint"]
    raw["sha256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(CheckpointError, match="fields"):
        CheckpointEnvelope.from_json(json.dumps(raw))


def test_checkpoint_rejects_duplicate_json_keys():
    with pytest.raises(CheckpointError, match="duplicate"):
        CheckpointEnvelope.from_json('{"checkpoint":{},"checkpoint":{},"sha256":"x"}')


@pytest.mark.parametrize("tick", [-1, True, 1.5, "2"])
def test_checkpoint_rejects_invalid_tick(tick):
    with pytest.raises(CheckpointError, match="tick"):
        CheckpointEnvelope(
            run_id="run-1",
            scheduler_id="fixed_step",
            tick=tick,
            config_fingerprint="a" * 64,
            model_state={},
            scheduler_state={},
            rng_snapshot="rng",
            run_manifest="manifest",
        )


def test_checkpoint_rejects_non_json_component_state():
    with pytest.raises(CheckpointError, match="non-JSON"):
        CheckpointEnvelope(
            run_id="run-1",
            scheduler_id="fixed_step",
            tick=0,
            config_fingerprint="a" * 64,
            model_state={"bad": object()},
            scheduler_state={},
            rng_snapshot="rng",
            run_manifest="manifest",
        )


def test_atomic_store_round_trip(tmp_path):
    path = tmp_path / "nested" / "run.checkpoint.json"
    checkpoint = sample_checkpoint()
    store = AtomicCheckpointStore()
    store.write(path, checkpoint)
    assert store.read(path) == checkpoint
    assert list(path.parent.glob(".*.tmp")) == []


def test_atomic_store_refuses_wrong_type(tmp_path):
    with pytest.raises(TypeError):
        AtomicCheckpointStore().write(tmp_path / "bad", object())


def test_store_reports_missing_checkpoint(tmp_path):
    with pytest.raises(CheckpointError, match="cannot read"):
        AtomicCheckpointStore().read(tmp_path / "missing.json")


class IntegerCodec:
    component_id = "population"
    schema_version = "population-v1"

    def encode(self, state):
        return {"count": state}

    def decode(self, payload):
        return payload["count"]


def test_codec_registry_round_trip():
    registry = StateCodecRegistry([IntegerCodec()])
    encoded = registry.encode_components({"population": 42})
    assert encoded == {
        "population": {
            "schema_version": "population-v1",
            "payload": {"count": 42},
        }
    }
    assert registry.decode_components(encoded) == {"population": 42}


def test_codec_registry_rejects_duplicate_component_ids():
    with pytest.raises(ValueError, match="already registered"):
        StateCodecRegistry([IntegerCodec(), IntegerCodec()])


def test_codec_registry_requires_exact_component_set():
    registry = StateCodecRegistry([IntegerCodec()])
    with pytest.raises(CheckpointError, match="component set mismatch"):
        registry.encode_components({})


def test_codec_registry_rejects_incompatible_schema_version():
    registry = StateCodecRegistry([IntegerCodec()])
    encoded = registry.encode_components({"population": 42})
    encoded["population"]["schema_version"] = "population-v2"
    with pytest.raises(CheckpointError, match="schema version"):
        registry.decode_components(encoded)


def test_codec_registry_rejects_malformed_component_record():
    registry = StateCodecRegistry([IntegerCodec()])
    with pytest.raises(CheckpointError, match="component record"):
        registry.decode_components({"population": {"payload": {}}})


def test_atomic_store_replace_failure_preserves_previous_checkpoint_and_cleans_temp(
    tmp_path, monkeypatch
):
    path = tmp_path / "run.checkpoint.json"
    store = AtomicCheckpointStore()
    original = sample_checkpoint()
    replacement = CheckpointEnvelope(
        run_id="run-1",
        scheduler_id="fixed_step",
        tick=13,
        config_fingerprint="a" * 64,
        model_state={"population": {"count": 8}},
        scheduler_state={"next_tick": 14, "queue": []},
        rng_snapshot='{"schema_version":"sds-rng-snapshot-v1"}',
        run_manifest='{"run_id":"run-1"}',
    )
    store.write(path, original)

    def fail_replace(source, destination):
        raise OSError("replace failed")

    monkeypatch.setattr(
        "social_dynamics_simulation.core.persistence.checkpointing.os.replace",
        fail_replace,
    )
    with pytest.raises(OSError, match="replace failed"):
        store.write(path, replacement)

    assert store.read(path) == original
    assert list(path.parent.glob(".*.tmp")) == []


def test_atomic_store_fsync_failure_preserves_previous_checkpoint_and_cleans_temp(
    tmp_path, monkeypatch
):
    path = tmp_path / "run.checkpoint.json"
    store = AtomicCheckpointStore()
    original = sample_checkpoint()
    replacement = CheckpointEnvelope(
        run_id="run-1",
        scheduler_id="fixed_step",
        tick=14,
        config_fingerprint="a" * 64,
        model_state={"population": {"count": 9}},
        scheduler_state={"next_tick": 15, "queue": []},
        rng_snapshot='{"schema_version":"sds-rng-snapshot-v1"}',
        run_manifest='{"run_id":"run-1"}',
    )
    store.write(path, original)

    def fail_fsync(descriptor):
        raise OSError("fsync failed")

    monkeypatch.setattr(
        "social_dynamics_simulation.core.persistence.checkpointing.os.fsync",
        fail_fsync,
    )
    with pytest.raises(OSError, match="fsync failed"):
        store.write(path, replacement)

    assert store.read(path) == original
    assert list(path.parent.glob(".*.tmp")) == []


@pytest.mark.parametrize(
    "state",
    [
        {1: "integer key"},
        {"nested": {False: "boolean key"}},
        {"nested": [{"deep": {2: "list-contained key"}}]},
    ],
)
def test_checkpoint_rejects_non_string_object_keys(state):
    with pytest.raises(CheckpointError, match="key.*must be a string"):
        CheckpointEnvelope(
            run_id="run-1",
            scheduler_id="fixed_step",
            tick=0,
            config_fingerprint="a" * 64,
            model_state=state,
            scheduler_state={},
            rng_snapshot="rng",
            run_manifest="manifest",
        )


def test_codec_registry_rejects_non_string_nested_payload_keys():
    registry = StateCodecRegistry([IntegerCodec()])
    with pytest.raises(CheckpointError, match="key.*must be a string"):
        registry.encode_components({"population": {1: "invalid key"}})
