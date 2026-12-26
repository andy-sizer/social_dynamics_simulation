"""Versioned, integrity-checked checkpoint envelopes and atomic local storage.

This module deliberately handles detached JSON data only. It never serialises
live Python objects and never performs executable deserialisation.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Protocol
from uuid import uuid4

CHECKPOINT_SCHEMA_VERSION = "sds-v3-checkpoint-v1"
ENCODING_ID = "sds-canonical-json-v1"
MAX_CHECKPOINT_BYTES = 128 * 1024 * 1024
_CHECKPOINT_ID = re.compile(r"[a-f0-9]{32}\Z")


class CheckpointError(ValueError):
    """Invalid, unsupported, or corrupt checkpoint data."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise CheckpointError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def _canonical_json(value: object) -> bytes:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeEncodeError) as exc:
        raise CheckpointError(f"checkpoint payload is not canonical JSON data: {exc}") from exc


def _parse_json(encoded: bytes) -> object:
    if not isinstance(encoded, bytes):
        raise TypeError("checkpoint data must be bytes")
    if len(encoded) > MAX_CHECKPOINT_BYTES:
        raise CheckpointError("checkpoint exceeds the maximum supported size")
    try:
        return json.loads(
            encoded.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=lambda value: (_ for _ in ()).throw(
                CheckpointError(f"non-finite JSON number is not permitted: {value}")
            ),
        )
    except CheckpointError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CheckpointError(f"invalid checkpoint JSON: {exc}") from exc


@dataclass(frozen=True, slots=True)
class CheckpointEnvelope:
    """Immutable canonical envelope; payload remains detached JSON bytes."""

    checkpoint_id: str
    payload_json: bytes
    integrity_sha256: str

    def __post_init__(self) -> None:
        if not isinstance(self.checkpoint_id, str) or _CHECKPOINT_ID.fullmatch(self.checkpoint_id) is None:
            raise CheckpointError("invalid checkpoint ID")
        parsed = _parse_json(self.payload_json)
        if not isinstance(parsed, dict) or _canonical_json(parsed) != self.payload_json:
            raise CheckpointError("checkpoint payload is not canonical JSON")
        if parsed.get("checkpoint_id") != self.checkpoint_id:
            raise CheckpointError("checkpoint ID does not match payload")
        expected = hashlib.sha256(self.payload_json).hexdigest()
        if self.integrity_sha256 != expected:
            raise CheckpointError("checkpoint integrity digest mismatch")

    @classmethod
    def create(cls, payload: Mapping[str, object]) -> "CheckpointEnvelope":
        if not isinstance(payload, Mapping):
            raise TypeError("checkpoint payload must be a mapping")
        detached = json.loads(_canonical_json(dict(payload)).decode("ascii"))
        if not isinstance(detached, dict):
            raise CheckpointError("checkpoint payload must be a JSON object")
        checkpoint_id = detached.get("checkpoint_id")
        if not isinstance(checkpoint_id, str) or _CHECKPOINT_ID.fullmatch(checkpoint_id) is None:
            raise CheckpointError("checkpoint_id must be 32 lowercase hexadecimal characters")
        if detached.get("schema_version") != CHECKPOINT_SCHEMA_VERSION:
            raise CheckpointError("unsupported checkpoint schema version")
        required = {
            "schema_version", "checkpoint_id", "run_id", "revision", "tick",
            "scheduler", "model", "config", "manifest", "rng_snapshot",
            "producer_cursors", "external_inputs",
        }
        if set(detached) != required:
            raise CheckpointError("checkpoint payload fields do not match the schema")
        if not isinstance(detached["run_id"], str) or not detached["run_id"]:
            raise CheckpointError("run_id must be a non-empty string")
        for field in ("revision", "tick"):
            value = detached[field]
            if type(value) is not int or value < 0:
                raise CheckpointError(f"{field} must be a non-negative integer")
        for field in ("scheduler", "model", "config", "manifest", "rng_snapshot",
                      "producer_cursors", "external_inputs"):
            if not isinstance(detached[field], dict):
                raise CheckpointError(f"{field} must be a JSON object")
        for field in ("scheduler", "model"):
            record = detached[field]
            required_record = (
                {"id", "implementation_version", "state_schema_version", "state"}
                if field == "scheduler"
                else {"id", "version", "state_schema_version", "state"}
            )
            if set(record) != required_record:
                raise CheckpointError(f"{field} checkpoint fields are invalid")
            for name in required_record - {"state"}:
                if not isinstance(record[name], str) or not record[name]:
                    raise CheckpointError(f"{field}.{name} must be a non-empty string")
            if not isinstance(record["state"], dict):
                raise CheckpointError(f"{field}.state must be a JSON object")
        if set(detached["config"]) != {
            "scheduler_id", "options", "rng_seed", "rng_seed_source",
            "source_config_fingerprint",
        }:
            raise CheckpointError("config checkpoint fields are invalid")
        if not isinstance(detached["config"]["options"], dict):
            raise CheckpointError("config.options must be a JSON object")
        if not isinstance(detached["manifest"], dict):
            raise CheckpointError("manifest must be a JSON object")
        if not isinstance(detached["rng_snapshot"], dict):
            raise CheckpointError("rng_snapshot must be a JSON object")
        encoded = _canonical_json(detached)
        if len(encoded) > MAX_CHECKPOINT_BYTES:
            raise CheckpointError("checkpoint exceeds the maximum supported size")
        return cls(checkpoint_id, encoded, hashlib.sha256(encoded).hexdigest())

    @property
    def payload(self) -> dict[str, object]:
        """Return a newly decoded detached copy of the checkpoint payload."""
        value = _parse_json(self.payload_json)
        assert isinstance(value, dict)
        return value

    def to_bytes(self) -> bytes:
        outer = {
            "encoding": ENCODING_ID,
            "payload": self.payload,
            "integrity_sha256": self.integrity_sha256,
        }
        encoded = _canonical_json(outer)
        if len(encoded) > MAX_CHECKPOINT_BYTES:
            raise CheckpointError("checkpoint envelope exceeds the maximum supported size")
        return encoded

    @classmethod
    def from_bytes(cls, encoded: bytes) -> "CheckpointEnvelope":
        outer = _parse_json(encoded)
        if not isinstance(outer, dict) or set(outer) != {
            "encoding", "payload", "integrity_sha256"
        }:
            raise CheckpointError("checkpoint envelope fields are invalid")
        if outer["encoding"] != ENCODING_ID:
            raise CheckpointError("unsupported checkpoint encoding")
        if _canonical_json(outer) != encoded:
            raise CheckpointError("checkpoint envelope is not canonically encoded")
        digest = outer["integrity_sha256"]
        if not isinstance(digest, str) or re.fullmatch(r"[a-f0-9]{64}", digest) is None:
            raise CheckpointError("checkpoint integrity digest is malformed")
        if not isinstance(outer["payload"], dict):
            raise CheckpointError("checkpoint payload must be an object")
        payload_bytes = _canonical_json(outer["payload"])
        actual = hashlib.sha256(payload_bytes).hexdigest()
        if actual != digest:
            raise CheckpointError("checkpoint integrity digest mismatch")
        return cls.create(outer["payload"])


class CheckpointStore(Protocol):
    """Storage boundary for immutable checkpoint envelopes."""

    def write_atomic(self, checkpoint_id: str, checkpoint_bytes: bytes) -> object: ...
    def read(self, checkpoint_id: str) -> CheckpointEnvelope: ...
    def list(self) -> tuple[str, ...]: ...


class LocalFileCheckpointStore:
    """Atomic local-file checkpoint storage for a single writer."""

    def __init__(self, directory: str | os.PathLike[str]) -> None:
        self.directory = Path(directory)

    @staticmethod
    def _validate_id(checkpoint_id: str) -> str:
        if not isinstance(checkpoint_id, str) or _CHECKPOINT_ID.fullmatch(checkpoint_id) is None:
            raise CheckpointError("invalid checkpoint ID")
        return checkpoint_id

    def _path(self, checkpoint_id: str) -> Path:
        return self.directory / f"{self._validate_id(checkpoint_id)}.sdsckpt"

    def write_atomic(self, checkpoint_id: str, checkpoint_bytes: bytes) -> Path:
        path = self._path(checkpoint_id)
        envelope = CheckpointEnvelope.from_bytes(checkpoint_bytes)
        if envelope.checkpoint_id != checkpoint_id:
            raise CheckpointError("checkpoint ID does not match storage key")
        if path.exists():
            raise CheckpointError("checkpoint IDs are immutable and cannot be overwritten")
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", dir=self.directory, prefix=".checkpoint-", suffix=".tmp",
                delete=False,
            ) as handle:
                temporary_path = handle.name
                handle.write(checkpoint_bytes)
                handle.flush()
                os.fsync(handle.fileno())
            # Verify the complete on-disk temporary file before publication.
            verified = CheckpointEnvelope.from_bytes(Path(temporary_path).read_bytes())
            if verified.integrity_sha256 != envelope.integrity_sha256:
                raise CheckpointError("temporary checkpoint verification failed")
            os.replace(temporary_path, path)
            temporary_path = None
            try:
                directory_fd = os.open(self.directory, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            except OSError:
                # Some platforms/filesystems do not support directory fsync.
                pass
            return path
        finally:
            if temporary_path is not None:
                try:
                    os.unlink(temporary_path)
                except FileNotFoundError:
                    pass

    def read(self, checkpoint_id: str) -> CheckpointEnvelope:
        path = self._path(checkpoint_id)
        try:
            data = path.read_bytes()
        except OSError as exc:
            raise CheckpointError(f"cannot read checkpoint {checkpoint_id}: {exc}") from exc
        envelope = CheckpointEnvelope.from_bytes(data)
        if envelope.checkpoint_id != checkpoint_id:
            raise CheckpointError("stored checkpoint ID does not match requested ID")
        return envelope

    def list(self) -> tuple[str, ...]:
        if not self.directory.exists():
            return ()
        return tuple(sorted(
            path.stem for path in self.directory.glob("*.sdsckpt")
            if _CHECKPOINT_ID.fullmatch(path.stem) is not None
        ))


def new_checkpoint_id() -> str:
    """Return a random 128-bit lowercase hexadecimal checkpoint identifier."""
    return uuid4().hex
