"""Versioned, integrity-checked checkpoint envelopes and atomic file storage.

This module deliberately stores explicit JSON-compatible state. It does not
serialize Python objects, scheduler generators, or executable code.
"""

# ruff: noqa: I001

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from social_dynamics_simulation.core.history import RunHistory, RunHistoryError


CHECKPOINT_SCHEMA_VERSION = "sds-checkpoint-v2"
LEGACY_CHECKPOINT_SCHEMA_VERSION = "sds-checkpoint-v1"


class CheckpointError(ValueError):
    """Invalid, incompatible, or corrupt checkpoint."""


class StateCodec(Protocol):
    """Explicit codec for one named component of simulation state."""

    component_id: str
    schema_version: str

    def encode(self, state: object) -> Mapping[str, object]: ...
    def decode(self, payload: Mapping[str, object]) -> object: ...


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise CheckpointError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def _require_string_object_keys(value: object, path: str = "$") -> None:
    """Reject Python mapping keys that JSON would silently coerce to strings."""
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str):
                raise CheckpointError(
                    f"checkpoint object key at {path} must be a string"
                )
            _require_string_object_keys(child, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            _require_string_object_keys(child, f"{path}[{index}]")


def _canonical_json(value: object) -> str:
    try:
        _require_string_object_keys(value)
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise CheckpointError(f"checkpoint contains non-JSON state: {exc}") from exc


@dataclass(frozen=True, slots=True)
class CheckpointEnvelope:
    """Detached portable state captured at a scheduler safe point."""

    run_id: str
    scheduler_id: str
    tick: int
    config_fingerprint: str
    model_state: Mapping[str, object]
    scheduler_state: Mapping[str, object]
    rng_snapshot: str
    run_manifest: str
    run_history_json: str | None = None
    schema_version: str = CHECKPOINT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        if self.schema_version not in {
            CHECKPOINT_SCHEMA_VERSION,
            LEGACY_CHECKPOINT_SCHEMA_VERSION,
        }:
            raise CheckpointError("unsupported checkpoint schema version")
        if self.schema_version == LEGACY_CHECKPOINT_SCHEMA_VERSION and (
            self.run_history_json is not None
        ):
            raise CheckpointError("legacy checkpoint schema cannot contain run history")
        if self.run_history_json is not None:
            if not isinstance(self.run_history_json, str) or not self.run_history_json:
                raise CheckpointError("run_history_json must be non-empty JSON text")
            try:
                history = RunHistory.from_json(self.run_history_json)
                if history.to_json() != self.run_history_json:
                    raise ValueError("history JSON must be canonical")
                last_tick = history.records[-1].tick if history.records else 0
                if history.run_id != self.run_id:
                    raise ValueError("history run ID does not match checkpoint")
                if history.active_scheduler != self.scheduler_id:
                    raise ValueError(
                        "history active scheduler does not match checkpoint"
                    )
                if last_tick > self.tick:
                    raise ValueError("history tick is later than checkpoint tick")
            except (RunHistoryError, TypeError, ValueError) as exc:
                raise CheckpointError(f"invalid checkpoint run history: {exc}") from exc
        for name in ("run_id", "scheduler_id", "config_fingerprint"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise CheckpointError(f"{name} must be a non-empty string")
        if type(self.tick) is not int or self.tick < 0:
            raise CheckpointError("tick must be a non-negative integer")
        if not isinstance(self.model_state, Mapping):
            raise CheckpointError("model_state must be a mapping")
        if not isinstance(self.scheduler_state, Mapping):
            raise CheckpointError("scheduler_state must be a mapping")
        if not isinstance(self.rng_snapshot, str) or not self.rng_snapshot:
            raise CheckpointError("rng_snapshot must be a non-empty string")
        if not isinstance(self.run_manifest, str) or not self.run_manifest:
            raise CheckpointError("run_manifest must be a non-empty string")
        # Validate all component state before accepting the envelope.
        _canonical_json(dict(self.model_state))
        _canonical_json(dict(self.scheduler_state))

    def _body(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "run_id": self.run_id,
            "scheduler_id": self.scheduler_id,
            "tick": self.tick,
            "config_fingerprint": self.config_fingerprint,
            "model_state": dict(self.model_state),
            "scheduler_state": dict(self.scheduler_state),
            "rng_snapshot": self.rng_snapshot,
            "run_manifest": self.run_manifest,
            **(
                {"run_history_json": self.run_history_json}
                if self.schema_version == CHECKPOINT_SCHEMA_VERSION
                else {}
            ),
        }

    def to_json(self) -> str:
        body = self._body()
        digest = hashlib.sha256(_canonical_json(body).encode("utf-8")).hexdigest()
        return _canonical_json({"checkpoint": body, "sha256": digest})

    @classmethod
    def from_json(cls, encoded: str) -> "CheckpointEnvelope":
        if not isinstance(encoded, str):
            raise TypeError("encoded checkpoint must be a string")
        try:
            raw = json.loads(encoded, object_pairs_hook=_unique_object)
            if not isinstance(raw, dict) or set(raw) != {"checkpoint", "sha256"}:
                raise CheckpointError("checkpoint document fields are invalid")
            body = raw["checkpoint"]
            if not isinstance(body, dict):
                raise CheckpointError("checkpoint body must be an object")
            expected = hashlib.sha256(_canonical_json(body).encode("utf-8")).hexdigest()
            if not isinstance(raw["sha256"], str) or raw["sha256"] != expected:
                raise CheckpointError("checkpoint integrity check failed")
            required = {
                "schema_version",
                "run_id",
                "scheduler_id",
                "tick",
                "config_fingerprint",
                "model_state",
                "scheduler_state",
                "rng_snapshot",
                "run_manifest",
            }
            schema = body.get("schema_version")
            if schema == CHECKPOINT_SCHEMA_VERSION:
                required.add("run_history_json")
            elif schema != LEGACY_CHECKPOINT_SCHEMA_VERSION:
                raise CheckpointError("unsupported checkpoint schema version")
            if set(body) != required:
                raise CheckpointError("checkpoint body fields are invalid")
            return cls(**body)
        except CheckpointError:
            raise
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            raise CheckpointError(f"invalid checkpoint: {exc}") from exc


class AtomicCheckpointStore:
    """Persist a checkpoint using same-directory write, fsync, and replace."""

    def write(
        self, path: str | os.PathLike[str], checkpoint: CheckpointEnvelope
    ) -> None:
        if not isinstance(checkpoint, CheckpointEnvelope):
            raise TypeError("checkpoint must be a CheckpointEnvelope")
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = checkpoint.to_json().encode("utf-8")
        fd, temporary = tempfile.mkstemp(
            prefix=f".{destination.name}.",
            suffix=".tmp",
            dir=str(destination.parent),
        )
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, destination)
            # Persist the directory entry where supported.
            try:
                directory_fd = os.open(destination.parent, os.O_RDONLY)
            except OSError:
                directory_fd = None
            if directory_fd is not None:
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
        except Exception:
            try:
                os.unlink(temporary)
            except FileNotFoundError:
                pass
            raise

    def read(self, path: str | os.PathLike[str]) -> CheckpointEnvelope:
        try:
            encoded = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            raise CheckpointError(f"cannot read checkpoint: {exc}") from exc
        return CheckpointEnvelope.from_json(encoded)


class StateCodecRegistry:
    """Resolve explicit codecs by stable component identifier."""

    def __init__(self, codecs: Iterable[StateCodec] = ()) -> None:
        self._codecs: dict[str, StateCodec] = {}
        for codec in codecs:
            self.register(codec)

    def register(self, codec: StateCodec) -> None:
        if not isinstance(codec.component_id, str) or not codec.component_id.strip():
            raise ValueError("codec component_id must be a non-empty string")
        if (
            not isinstance(codec.schema_version, str)
            or not codec.schema_version.strip()
        ):
            raise ValueError("codec schema_version must be a non-empty string")
        if not callable(codec.encode) or not callable(codec.decode):
            raise TypeError("codec must provide callable encode and decode methods")
        if codec.component_id in self._codecs:
            raise ValueError(f"codec already registered: {codec.component_id}")
        self._codecs[codec.component_id] = codec

    @property
    def component_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._codecs))

    def encode_components(self, states: Mapping[str, object]) -> dict[str, object]:
        if not isinstance(states, Mapping):
            raise TypeError("states must be a mapping")
        if set(states) != set(self._codecs):
            missing = sorted(set(self._codecs) - set(states))
            extra = sorted(set(states) - set(self._codecs))
            raise CheckpointError(
                f"component set mismatch; missing={missing}, extra={extra}"
            )
        encoded: dict[str, object] = {}
        for component_id in sorted(self._codecs):
            codec = self._codecs[component_id]
            payload = codec.encode(states[component_id])
            if not isinstance(payload, Mapping):
                raise CheckpointError(
                    f"codec {component_id!r} did not return a mapping"
                )
            encoded[component_id] = {
                "schema_version": codec.schema_version,
                "payload": dict(payload),
            }
        _canonical_json(encoded)
        return encoded

    def decode_components(self, encoded: Mapping[str, object]) -> dict[str, object]:
        if not isinstance(encoded, Mapping) or set(encoded) != set(self._codecs):
            raise CheckpointError(
                "encoded component set does not match registered codecs"
            )
        decoded: dict[str, object] = {}
        for component_id in sorted(self._codecs):
            codec = self._codecs[component_id]
            record = encoded[component_id]
            if not isinstance(record, Mapping) or set(record) != {
                "schema_version",
                "payload",
            }:
                raise CheckpointError(
                    f"invalid encoded component record: {component_id}"
                )
            if record["schema_version"] != codec.schema_version:
                raise CheckpointError(
                    f"unsupported schema version for component {component_id!r}"
                )
            payload = record["payload"]
            if not isinstance(payload, Mapping):
                raise CheckpointError(
                    f"component payload must be a mapping: {component_id}"
                )
            decoded[component_id] = codec.decode(payload)
        return decoded
