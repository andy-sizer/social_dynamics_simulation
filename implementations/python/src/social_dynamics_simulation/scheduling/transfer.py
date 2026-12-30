"""Versioned JSON-only envelope for cross-scheduler state transfer."""

# ruff: noqa: I001

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from social_dynamics_simulation.core.history import RunHistory, RunHistoryError


TRANSFER_SCHEMA_VERSION = "sds-scheduler-transfer-v1"


class SchedulerTransferError(ValueError):
    """Raised when a scheduler transfer envelope is invalid."""


def _canonical(value: Any) -> str:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise SchedulerTransferError("transfer data must be finite JSON data") from exc


def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise SchedulerTransferError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


@dataclass(frozen=True, slots=True)
class SchedulerTransferEnvelope:
    """Detached logical state needed to prepare a target scheduler.

    This record deliberately contains data, not backend objects, callbacks,
    generator frames, heaps, event handles, or other executable internals.
    """

    run_id: str
    source_scheduler_id: str
    target_scheduler_id: str
    operation_revision: int
    model_tick: int
    capability_profile: str
    source_adapter_schema: str
    target_adapter_schema: str
    model_state: dict[str, Any]
    scheduler_state: dict[str, Any]
    rng_snapshot: str
    run_manifest: str
    run_history_json: str
    config_fingerprint: str
    schema_version: str = TRANSFER_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for name in (
            "run_id",
            "source_scheduler_id",
            "target_scheduler_id",
            "capability_profile",
            "source_adapter_schema",
            "target_adapter_schema",
            "config_fingerprint",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise SchedulerTransferError(f"{name} must be a non-empty string")
        if self.source_scheduler_id == self.target_scheduler_id:
            raise SchedulerTransferError("source and target schedulers must differ")
        if type(self.operation_revision) is not int or self.operation_revision < 0:
            raise SchedulerTransferError(
                "operation_revision must be a non-negative integer"
            )
        if type(self.model_tick) is not int or self.model_tick < 0:
            raise SchedulerTransferError("model_tick must be a non-negative integer")
        if self.schema_version != TRANSFER_SCHEMA_VERSION:
            raise SchedulerTransferError("unsupported transfer schema version")
        if not isinstance(self.model_state, dict) or not isinstance(
            self.scheduler_state, dict
        ):
            raise SchedulerTransferError(
                "model_state and scheduler_state must be objects"
            )
        if not isinstance(self.rng_snapshot, str) or not self.rng_snapshot:
            raise SchedulerTransferError(
                "rng_snapshot must be non-empty canonical JSON"
            )
        if not isinstance(self.run_manifest, str) or not self.run_manifest:
            raise SchedulerTransferError(
                "run_manifest must be non-empty canonical JSON"
            )
        if not isinstance(self.run_history_json, str) or not self.run_history_json:
            raise SchedulerTransferError(
                "run_history_json must be non-empty canonical JSON"
            )
        for label, encoded in (
            ("rng_snapshot", self.rng_snapshot),
            ("run_manifest", self.run_manifest),
        ):
            try:
                parsed = json.loads(encoded, object_pairs_hook=_reject_duplicates)
            except (json.JSONDecodeError, TypeError) as exc:
                raise SchedulerTransferError(f"{label} is invalid JSON") from exc
            if _canonical(parsed) != encoded:
                raise SchedulerTransferError(f"{label} must be canonical JSON")
        try:
            run_history = RunHistory.from_json(self.run_history_json)
            if run_history.to_json() != self.run_history_json:
                raise RunHistoryError("run history JSON is not canonical")
        except RunHistoryError as exc:
            raise SchedulerTransferError("run history is invalid") from exc
        if run_history.run_id != self.run_id:
            raise SchedulerTransferError(
                "run history identity does not match transfer run_id"
            )
        if run_history.active_scheduler != self.target_scheduler_id:
            raise SchedulerTransferError(
                "run history active scheduler does not match transfer target"
            )
        if run_history.records and run_history.records[-1].tick > self.model_tick:
            raise SchedulerTransferError(
                "run history tick is later than transfer model tick"
            )
        # Round-trip validates nested values and detaches mutable input.
        object.__setattr__(
            self, "model_state", json.loads(_canonical(self.model_state))
        )
        object.__setattr__(
            self, "scheduler_state", json.loads(_canonical(self.scheduler_state))
        )

    def body(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "run_id": self.run_id,
            "source_scheduler_id": self.source_scheduler_id,
            "target_scheduler_id": self.target_scheduler_id,
            "operation_revision": self.operation_revision,
            "model_tick": self.model_tick,
            "capability_profile": self.capability_profile,
            "source_adapter_schema": self.source_adapter_schema,
            "target_adapter_schema": self.target_adapter_schema,
            "model_state": self.model_state,
            "scheduler_state": self.scheduler_state,
            "rng_snapshot": self.rng_snapshot,
            "run_manifest": self.run_manifest,
            "run_history_json": self.run_history_json,
            "config_fingerprint": self.config_fingerprint,
        }

    def to_json(self) -> str:
        body = self.body()
        digest = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
        return _canonical({"body": body, "sha256": digest})

    @classmethod
    def from_json(cls, encoded: str) -> SchedulerTransferEnvelope:
        try:
            envelope = json.loads(encoded, object_pairs_hook=_reject_duplicates)
        except (json.JSONDecodeError, TypeError) as exc:
            raise SchedulerTransferError("invalid transfer JSON") from exc
        if not isinstance(envelope, dict) or set(envelope) != {"body", "sha256"}:
            raise SchedulerTransferError("invalid transfer envelope fields")
        body = envelope["body"]
        expected = {
            "schema_version",
            "run_id",
            "source_scheduler_id",
            "target_scheduler_id",
            "operation_revision",
            "model_tick",
            "capability_profile",
            "source_adapter_schema",
            "target_adapter_schema",
            "model_state",
            "scheduler_state",
            "rng_snapshot",
            "run_manifest",
            "run_history_json",
            "config_fingerprint",
        }
        if not isinstance(body, dict) or set(body) != expected:
            raise SchedulerTransferError("invalid transfer body fields")
        digest = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
        if envelope["sha256"] != digest:
            raise SchedulerTransferError("transfer integrity check failed")
        if _canonical(envelope) != encoded:
            raise SchedulerTransferError("transfer envelope must be canonical JSON")
        return cls(**body)


SCHEDULER_IDS = (
    "fixed_step",
    "mason_event",
    "simpy_process",
    "mesa_hybrid_abm",
    "engine_hybrid",
)


def initial_switch_matrix() -> dict[tuple[str, str], str]:
    """Return all 20 directed pairs as NOT_ASSESSED, never inferred supported."""
    return {
        (source, target): "NOT_ASSESSED"
        for source in SCHEDULER_IDS
        for target in SCHEDULER_IDS
        if source != target
    }


@dataclass(frozen=True, slots=True)
class SchedulerTransferProfile:
    """Explicit directed translation from one adapter state schema to another."""

    source_scheduler_id: str
    target_scheduler_id: str
    profile_id: str
    source_schema: str
    target_schema: str
    translate_state: Callable[[Mapping[str, Any]], Mapping[str, Any]]
    evidence_refs: tuple[str, ...]

    def __post_init__(self) -> None:
        for name in (
            "source_scheduler_id",
            "target_scheduler_id",
            "profile_id",
            "source_schema",
            "target_schema",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise SchedulerTransferError(f"{name} must be non-empty")
        if self.source_scheduler_id == self.target_scheduler_id:
            raise SchedulerTransferError("transfer profile must be directed")
        if not callable(self.translate_state):
            raise SchedulerTransferError("translate_state must be callable")
        refs = tuple(self.evidence_refs)
        if not refs or not all(isinstance(ref, str) and ref.strip() for ref in refs):
            raise SchedulerTransferError(
                "transfer profiles require non-empty evidence references"
            )
        object.__setattr__(self, "evidence_refs", refs)

    def translate(self, source_state: Mapping[str, Any]) -> dict[str, Any]:
        """Return detached finite-JSON target state; never mutate source state."""
        if not isinstance(source_state, Mapping):
            raise SchedulerTransferError("source scheduler state must be a mapping")
        detached_source = json.loads(_canonical(dict(source_state)))
        try:
            target_state = self.translate_state(detached_source)
        except Exception as exc:
            raise SchedulerTransferError(
                f"state translation failed for {self.profile_id}: {exc}"
            ) from exc
        if not isinstance(target_state, Mapping):
            raise SchedulerTransferError("state translator must return a mapping")
        try:
            return json.loads(_canonical(dict(target_state)))
        except SchedulerTransferError as exc:
            raise SchedulerTransferError(
                "translated scheduler state must be finite JSON data"
            ) from exc


class SchedulerTransferProfileRegistry:
    """Stores explicit, directed adapter-state translators; no inferred pairs."""

    def __init__(self) -> None:
        self._profiles: dict[tuple[str, str], SchedulerTransferProfile] = {}

    def register(self, profile: SchedulerTransferProfile) -> None:
        if not isinstance(profile, SchedulerTransferProfile):
            raise TypeError("profile must be a SchedulerTransferProfile")
        key = (profile.source_scheduler_id, profile.target_scheduler_id)
        if key in self._profiles:
            raise SchedulerTransferError(
                f"transfer profile already registered for {key[0]} -> {key[1]}"
            )
        self._profiles[key] = profile

    def resolve(self, source: str, target: str) -> SchedulerTransferProfile:
        try:
            return self._profiles[(source, target)]
        except KeyError as exc:
            raise SchedulerTransferError(
                f"no transfer profile registered for {source} -> {target}"
            ) from exc

    @property
    def profiles(self) -> tuple[SchedulerTransferProfile, ...]:
        return tuple(self._profiles.values())
