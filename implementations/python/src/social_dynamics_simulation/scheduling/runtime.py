"""Runtime-owned lifecycle for independent scheduler-backed simulation runs.

Public methods return immutable detached snapshots and results. Mutable model
state and scheduler adapters remain private to the runtime.
"""

# ruff: noqa: I001

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from threading import Lock, RLock
from types import MappingProxyType
from typing import Protocol, runtime_checkable
from uuid import uuid4

from social_dynamics_simulation.core.persistence import (
    CheckpointEnvelope,
    StateCodecRegistry,
)
from social_dynamics_simulation.core.history import (
    AtomicRunHistoryStore,
    RunHistory,
    RunHistoryError,
    RunHistoryRecorder,
)
from social_dynamics_simulation.core.randomness import (
    RNGDescriptor,
    RunRandomStreams,
)
from social_dynamics_simulation.scheduling.transfer import (
    SchedulerTransferEnvelope,
    SchedulerTransferProfileRegistry,
    SchedulerTransferError,
)
from social_dynamics_simulation.scheduling.compatibility import (
    CompatibilityMatrixError,
    SwitchCompatibilityMatrix,
)


@dataclass(frozen=True, slots=True)
class RunConfig:
    """Configuration supplied when a simulation run is created."""

    scheduler_id: str | None = None
    options: Mapping[str, object] = field(default_factory=dict)
    rng_seed: int | None = None
    rng_seed_source: str = "caller"
    source_config_fingerprint: str | None = None
    handler_versions_used: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.scheduler_id is not None and (
            not isinstance(self.scheduler_id, str) or not self.scheduler_id.strip()
        ):
            raise ValueError("scheduler_id must be a non-empty string or None")
        if not isinstance(self.options, Mapping):
            raise TypeError("options must be a mapping")
        if self.source_config_fingerprint is not None and (
            not isinstance(self.source_config_fingerprint, str)
            or len(self.source_config_fingerprint) != 64
            or any(
                char not in "0123456789abcdef"
                for char in self.source_config_fingerprint
            )
        ):
            raise ValueError(
                "source_config_fingerprint must be a lowercase SHA-256 hex digest"
            )
        if not isinstance(self.handler_versions_used, Mapping):
            raise TypeError("handler_versions_used must be a mapping")
        versions: dict[str, str] = {}
        for event_type, version in self.handler_versions_used.items():
            if (
                not isinstance(event_type, str)
                or not event_type.strip()
                or not isinstance(version, str)
                or not version.strip()
            ):
                raise ValueError(
                    "handler versions require non-empty string keys and values"
                )
            versions[event_type] = version
        object.__setattr__(
            self,
            "handler_versions_used",
            MappingProxyType(dict(sorted(versions.items()))),
        )
        if not isinstance(self.rng_seed_source, str) or self.rng_seed_source not in {
            "caller",
            "os_entropy",
        }:
            raise ValueError("rng_seed_source must be 'caller' or 'os_entropy'")
        if self.rng_seed_source == "caller":
            if type(self.rng_seed) is not int or not 0 <= self.rng_seed < (1 << 128):
                raise ValueError(
                    "caller RNG policy requires an unsigned 128-bit rng_seed"
                )
        elif self.rng_seed is not None:
            raise ValueError(
                "rng_seed must be omitted when rng_seed_source is 'os_entropy'"
            )
        object.__setattr__(self, "options", MappingProxyType(dict(self.options)))


@runtime_checkable
class SchedulerBackend(Protocol):
    """Lifecycle-aware adapter boundary."""

    def initialize(self, run_context: RunContext) -> None: ...
    def advance_to(self, horizon: int) -> int: ...
    @property
    def current_time(self) -> int: ...
    @property
    def failed(self) -> bool: ...
    @property
    def completion_status(self) -> str: ...
    def close(self) -> None: ...


SchedulerFactory = Callable[[RunConfig], SchedulerBackend]


@dataclass(frozen=True, slots=True)
class RunContext:
    """Run-scoped inputs supplied to every scheduler adapter at initialization."""

    simulation_state: object
    rng: RunRandomStreams
    history_recorder: RunHistoryRecorder | None = None
    run_id: str | None = None
    model_history_producers: object | None = None

    def __post_init__(self) -> None:
        if self.run_id is not None and (
            not isinstance(self.run_id, str) or not self.run_id.strip()
        ):
            raise ValueError("run_id must be a non-empty string or None")

    def bind_history_to(self, *producers: object) -> None:
        """Bind model event/observation producers to this run's append-only history.

        Producers must expose bind_history_recorder(recorder). Validate every
        producer before binding any of them, so a malformed provider cannot
        leave only part of the model connected to run history.
        """
        if self.history_recorder is None:
            raise RuntimeError("this run context has no history recorder")
        binders = []
        for producer in producers:
            binder = getattr(producer, "bind_history_recorder", None)
            if not callable(binder):
                raise TypeError(
                    "every history producer must provide bind_history_recorder()"
                )
            binders.append(binder)
        for binder in binders:
            binder(self.history_recorder)


@dataclass(frozen=True, slots=True)
class RunManifest:
    """Immutable reproducibility metadata captured before the first RNG draw."""

    schema_version: str
    run_id: str
    initial_scheduler_id: str
    scheduler_id: str
    config_version: str
    config_fingerprint: str | None
    source_config_fingerprint: str | None
    rng_descriptor: RNGDescriptor
    handler_versions_used: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.handler_versions_used, Mapping):
            raise TypeError("handler_versions_used must be a mapping")
        versions: dict[str, str] = {}
        for event_type, version in self.handler_versions_used.items():
            if (
                not isinstance(event_type, str)
                or not event_type.strip()
                or not isinstance(version, str)
                or not version.strip()
            ):
                raise ValueError(
                    "handler versions require non-empty string keys and values"
                )
            versions[event_type] = version
        object.__setattr__(
            self,
            "handler_versions_used",
            MappingProxyType(dict(sorted(versions.items()))),
        )

    def to_json(self) -> str:
        """Return canonical JSON with the exact root seed and its provenance."""
        payload = {
            "schema_version": self.schema_version,
            "run_id": self.run_id,
            "initial_scheduler_id": self.initial_scheduler_id,
            "scheduler_id": self.scheduler_id,
            "config_version": self.config_version,
            "config_fingerprint": self.config_fingerprint,
            "source_config_fingerprint": self.source_config_fingerprint,
            "rng": {
                "algorithm_id": self.rng_descriptor.algorithm_id,
                "algorithm_version": self.rng_descriptor.algorithm_version,
                "root_seed": str(self.rng_descriptor.root_seed),
                "derivation_schema_version": self.rng_descriptor.derivation_schema_version,
                "seed_origin": self.rng_descriptor.seed_origin,
            },
        }
        if self.schema_version == "sds-run-manifest-v3":
            payload["handler_versions_used"] = dict(self.handler_versions_used)
        return json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )


class RuntimeErrorCode:
    UNKNOWN_RUN = "UNKNOWN_RUN"
    INVALID_TRANSITION = "INVALID_TRANSITION"
    RUN_BUSY = "RUN_BUSY"
    INVALID_TARGET = "INVALID_TARGET"
    INITIALIZATION_FAILED = "INITIALIZATION_FAILED"
    ADVANCEMENT_FAILED = "ADVANCEMENT_FAILED"
    CLEANUP_FAILED = "CLEANUP_FAILED"
    ADAPTER_CONTRACT = "ADAPTER_CONTRACT"
    SWITCH_NOT_ASSESSED = "SWITCH_NOT_ASSESSED"
    SWITCH_UNSUPPORTED = "SWITCH_UNSUPPORTED"
    SWITCH_PREPARE_FAILED = "SWITCH_PREPARE_FAILED"


class RuntimeLifecycleError(RuntimeError):
    """Stable, machine-readable lifecycle operation failure."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True, slots=True)
class SchedulerRegistration:
    scheduler_id: str
    factory: SchedulerFactory
    description: str
    capabilities: frozenset[str] = frozenset()
    supports_state_export: bool = False
    supports_state_import: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.scheduler_id, str) or not self.scheduler_id.strip():
            raise ValueError("scheduler_id must be a non-empty string")
        if not callable(self.factory):
            raise TypeError("factory must be callable")
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("description must be a non-empty string")
        if not all(
            isinstance(item, str) and item.strip() for item in self.capabilities
        ):
            raise ValueError("capabilities must contain non-empty strings")


@dataclass(frozen=True, slots=True)
class SchedulerInfo:
    scheduler_id: str
    description: str
    capabilities: frozenset[str]
    supports_state_export: bool
    supports_state_import: bool
    is_default: bool


@dataclass(frozen=True, slots=True)
class RunSnapshot:
    """Detached immutable view; contains no backend, model or config objects."""

    schema_version: str
    run_id: str
    revision: int
    state: str
    tick: int
    scheduler_id: str
    config_version: str
    config_fingerprint: str | None
    rng_algorithm_id: str
    rng_algorithm_version: str
    rng_derivation_schema_version: str
    rng_seed_origin: str
    failure_summary: str | None = None


@dataclass(frozen=True, slots=True)
class SchedulerSwitchResult:
    """Detached, versioned outcome of a scheduler-switch request."""

    schema_version: str
    run_id: str
    operation_revision: int
    source_scheduler_id: str
    requested_target_scheduler_id: str
    outcome: str
    resulting_scheduler_id: str
    model_tick: int
    reason_code: str | None = None
    diagnostic: str | None = None


@dataclass(frozen=True, slots=True)
class AdvanceResult:
    """Immutable record of one explicit exclusive-horizon advancement."""

    schema_version: str
    run_id: str
    revision: int
    requested_target_tick: int
    resulting_tick: int
    scheduler_actions_executed: int
    outcome: str
    diagnostics: tuple[str, ...] = ()


@dataclass(slots=True)
class _RunRecord:
    run_id: str
    config: RunConfig
    scheduler_id: str
    backend: SchedulerBackend | None
    context: RunContext
    manifest: RunManifest
    history: RunHistory | None = None
    state: str = "created"
    revision: int = 0
    failure_summary: str | None = None
    tick: int = 0
    mutation_lock: Lock = field(default_factory=Lock)
    snapshot: RunSnapshot | None = None


class SchedulerRegistry:
    """Thread-safe registry of executable scheduler factories."""

    def __init__(self, default_scheduler_id: str | None = None) -> None:
        self._registrations: dict[str, SchedulerRegistration] = {}
        self._default_scheduler_id = default_scheduler_id
        self._lock = RLock()

    @property
    def default_scheduler_id(self) -> str | None:
        with self._lock:
            return self._default_scheduler_id

    def register(
        self, registration: SchedulerRegistration, *, make_default: bool = False
    ) -> None:
        if not isinstance(registration, SchedulerRegistration):
            raise TypeError("registration must be a SchedulerRegistration")
        with self._lock:
            if registration.scheduler_id in self._registrations:
                raise ValueError(
                    f"scheduler already registered: {registration.scheduler_id}"
                )
            self._registrations[registration.scheduler_id] = registration
            if make_default:
                self._default_scheduler_id = registration.scheduler_id

    def set_default(self, scheduler_id: str) -> None:
        with self._lock:
            if scheduler_id not in self._registrations:
                raise KeyError(f"unknown scheduler: {scheduler_id}")
            self._default_scheduler_id = scheduler_id

    def available_schedulers(self) -> tuple[SchedulerInfo, ...]:
        with self._lock:
            return tuple(
                SchedulerInfo(
                    item.scheduler_id,
                    item.description,
                    item.capabilities,
                    item.supports_state_export,
                    item.supports_state_import,
                    item.scheduler_id == self._default_scheduler_id,
                )
                for item in self._registrations.values()
            )

    def registration(self, scheduler_id: str) -> SchedulerRegistration:
        """Return the immutable registration for a known scheduler."""
        with self._lock:
            registration = self._registrations.get(scheduler_id)
        if registration is None:
            raise KeyError(f"unknown scheduler: {scheduler_id}")
        return registration

    def create_backend(self, config: RunConfig) -> tuple[str, SchedulerBackend]:
        if not isinstance(config, RunConfig):
            raise TypeError("config must be a RunConfig")
        with self._lock:
            scheduler_id = config.scheduler_id or self._default_scheduler_id
            if scheduler_id is None:
                raise RuntimeError("no scheduler selected and no default is configured")
            registration = self._registrations.get(scheduler_id)
            if registration is None:
                raise KeyError(f"unknown scheduler: {scheduler_id}")
        resolved = RunConfig(
            scheduler_id=scheduler_id,
            options=config.options,
            rng_seed=config.rng_seed,
            rng_seed_source=config.rng_seed_source,
            source_config_fingerprint=config.source_config_fingerprint,
            handler_versions_used=config.handler_versions_used,
        )
        backend = registration.factory(resolved)
        if not isinstance(backend, SchedulerBackend):
            raise TypeError(
                f"scheduler factory {scheduler_id!r} did not return a lifecycle "
                "SchedulerBackend (initialize, advance_to, current_time, failed, "
                "completion_status and close are required)"
            )
        return scheduler_id, backend


class SchedulerRuntime:
    """Owns run state, serializes mutations per run, and publishes snapshots."""

    CONFIG_VERSION = "runtime-config-v2"
    SNAPSHOT_VERSION = "run-snapshot-v2"
    ADVANCE_VERSION = "advance-result-v1"
    SWITCH_RESULT_VERSION = "scheduler-switch-result-v1"
    TERMINAL = frozenset({"stopped", "completed", "failed"})

    def __init__(
        self,
        registry: SchedulerRegistry,
        *,
        history_store: AtomicRunHistoryStore | None = None,
        transfer_profiles: SchedulerTransferProfileRegistry | None = None,
        compatibility_matrix: SwitchCompatibilityMatrix | None = None,
    ) -> None:
        if not isinstance(registry, SchedulerRegistry):
            raise TypeError("registry must be a SchedulerRegistry")
        if history_store is not None and not isinstance(
            history_store, AtomicRunHistoryStore
        ):
            raise TypeError("history_store must be an AtomicRunHistoryStore or None")
        self.registry = registry
        self.history_store = history_store
        if compatibility_matrix is not None and not isinstance(
            compatibility_matrix, SwitchCompatibilityMatrix
        ):
            raise TypeError(
                "compatibility_matrix must be a SwitchCompatibilityMatrix or None"
            )
        self.compatibility_matrix = compatibility_matrix or SwitchCompatibilityMatrix()
        if transfer_profiles is not None and not isinstance(
            transfer_profiles, SchedulerTransferProfileRegistry
        ):
            raise TypeError(
                "transfer_profiles must be a SchedulerTransferProfileRegistry or None"
            )
        self.transfer_profiles = transfer_profiles or SchedulerTransferProfileRegistry()
        self._runs: dict[str, _RunRecord] = {}
        self._lock = RLock()

    @staticmethod
    def _fingerprint(config: RunConfig) -> str | None:
        try:
            encoded = json.dumps(
                {
                    "scheduler_id": config.scheduler_id,
                    "options": dict(config.options),
                    "rng_seed": str(config.rng_seed)
                    if config.rng_seed is not None
                    else None,
                    "rng_seed_source": config.rng_seed_source,
                    "source_config_fingerprint": config.source_config_fingerprint,
                    **(
                        {"handler_versions_used": dict(config.handler_versions_used)}
                        if config.handler_versions_used
                        else {}
                    ),
                },
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("utf-8")
        except (TypeError, ValueError):
            return None
        return hashlib.sha256(encoded).hexdigest()

    def _persist_history_for(self, record: _RunRecord, history: RunHistory) -> None:
        if self.history_store is not None:
            self.history_store.save(history)

    def _persist_history(self, record: _RunRecord) -> None:
        if self.history_store is not None and record.history is not None:
            self.history_store.save(record.history)

    def _close_history_segment(self, record: _RunRecord, reason: str) -> None:
        if record.history is not None and record.history.active_scheduler is not None:
            record.history.end_segment(record.scheduler_id, record.tick, reason)
            self._persist_history(record)

    def _publish(self, record: _RunRecord) -> RunSnapshot:
        tick = record.tick
        if record.backend is not None:
            try:
                tick = record.backend.current_time
                record.tick = tick
            except Exception:
                pass
        record.revision += 1
        record.snapshot = RunSnapshot(
            self.SNAPSHOT_VERSION,
            record.run_id,
            record.revision,
            record.state,
            tick,
            record.scheduler_id,
            self.CONFIG_VERSION,
            self._fingerprint(record.config),
            record.manifest.rng_descriptor.algorithm_id,
            record.manifest.rng_descriptor.algorithm_version,
            record.manifest.rng_descriptor.derivation_schema_version,
            record.manifest.rng_descriptor.seed_origin,
            record.failure_summary,
        )
        return record.snapshot

    def create_run(
        self, config: RunConfig, *, initial_state: object = None
    ) -> RunSnapshot:
        """Create a run with explicit RNG provenance before adapter initialization."""
        if not isinstance(config, RunConfig):
            raise TypeError(
                "config must be a RunConfig with an explicit RNG seed policy"
            )
        scheduler_id, backend = self.registry.create_backend(config)
        resolved = RunConfig(
            scheduler_id=scheduler_id,
            options=config.options,
            rng_seed=config.rng_seed,
            rng_seed_source=config.rng_seed_source,
            source_config_fingerprint=config.source_config_fingerprint,
            handler_versions_used=config.handler_versions_used,
        )
        rng = (
            RunRandomStreams(resolved.rng_seed)
            if resolved.rng_seed_source == "caller"
            else RunRandomStreams.from_entropy()
        )
        run_id = str(uuid4())
        fingerprint = self._fingerprint(resolved)
        manifest = RunManifest(
            "sds-run-manifest-v3",
            run_id,
            scheduler_id,
            scheduler_id,
            self.CONFIG_VERSION,
            fingerprint,
            resolved.source_config_fingerprint,
            rng.descriptor,
            resolved.handler_versions_used,
        )
        history = RunHistory(run_id)
        history.start_segment(scheduler_id, 0)
        context = RunContext(
            initial_state, rng, RunHistoryRecorder(history), run_id=run_id
        )
        record = _RunRecord(
            run_id, resolved, scheduler_id, backend, context, manifest, history=history
        )
        with self._lock:
            self._runs[record.run_id] = record
        try:
            backend.initialize(context)
        except Exception as exc:
            record.state = "failed"
            record.failure_summary = f"initialization: {type(exc).__name__}: {exc}"
            self._close_history_segment(record, "initialization_failed")
            try:
                backend.close()
            except Exception as cleanup_exc:
                record.failure_summary += (
                    f"; cleanup: {type(cleanup_exc).__name__}: {cleanup_exc}"
                )
            return self._publish(record)
        self._persist_history(record)
        return self._publish(record)

    def checkpoint_run(
        self,
        run_id: str,
        *,
        state_codecs: StateCodecRegistry,
        model_components: Mapping[str, object],
    ) -> CheckpointEnvelope:
        """Capture an explicit portable checkpoint at a completed safe point.

        The caller supplies named authoritative model components; each must
        have a registered explicit codec. No Python object serialization is
        performed. The backend must advertise and implement state export.
        """
        if not isinstance(state_codecs, StateCodecRegistry):
            raise TypeError("state_codecs must be a StateCodecRegistry")
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            self._require_state(record, {"running", "paused"}, "checkpoint")
            registration = self.registry.registration(record.scheduler_id)
            if not (
                registration.supports_state_export
                and registration.supports_state_import
            ):
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    f"scheduler {record.scheduler_id!r} does not support checkpoint export and import",
                )
            backend = record.backend
            if backend is None:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    "run has no live scheduler backend",
                )
            export_state = getattr(backend, "export_state", None)
            import_state = getattr(backend, "import_state", None)
            if not callable(export_state) or not callable(import_state):
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    "scheduler advertises checkpoint support but lacks export_state() or import_state()",
                )
            try:
                scheduler_state = export_state()
                if not isinstance(scheduler_state, Mapping):
                    raise TypeError("scheduler export_state() must return a mapping")
                tick = backend.current_time
                if type(tick) is not int or tick != record.tick:
                    raise ValueError("runtime and scheduler ticks do not match")
                encoded_model = state_codecs.encode_components(model_components)
                rng_snapshot = record.context.rng.to_snapshot_json()
                return CheckpointEnvelope(
                    run_id=record.run_id,
                    scheduler_id=record.scheduler_id,
                    tick=tick,
                    config_fingerprint=self._fingerprint(record.config) or "",
                    model_state=encoded_model,
                    scheduler_state=dict(scheduler_state),
                    rng_snapshot=rng_snapshot,
                    run_manifest=record.manifest.to_json(),
                    run_history_json=(
                        record.history.to_json() if record.history is not None else None
                    ),
                )
            except RuntimeLifecycleError:
                raise
            except Exception as exc:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    f"checkpoint capture failed: {type(exc).__name__}: {exc}",
                ) from exc
        finally:
            record.mutation_lock.release()

    def restore_checkpoint(
        self,
        checkpoint: CheckpointEnvelope,
        *,
        config: RunConfig,
        state_codecs: StateCodecRegistry,
        model_state_factory: Callable[[Mapping[str, object]], object],
        run_history: RunHistory | None = None,
    ) -> RunSnapshot:
        """Restore a checkpoint into a fresh runtime as a paused run.

        The model-state factory reconstructs the application's authoritative
        state from explicitly decoded components. The selected scheduler must
        support import and must accept the checkpoint's scheduler-state schema.
        """
        if not isinstance(checkpoint, CheckpointEnvelope):
            raise TypeError("checkpoint must be a CheckpointEnvelope")
        if not isinstance(config, RunConfig):
            raise TypeError("config must be a RunConfig")
        if not isinstance(state_codecs, StateCodecRegistry):
            raise TypeError("state_codecs must be a StateCodecRegistry")
        if not callable(model_state_factory):
            raise TypeError("model_state_factory must be callable")
        if run_history is not None and not isinstance(run_history, RunHistory):
            raise TypeError("run_history must be a RunHistory or None")
        scheduler_id = checkpoint.scheduler_id
        restored_history = None
        try:
            if checkpoint.run_history_json is not None:
                restored_history = RunHistory.from_json(checkpoint.run_history_json)
            if run_history is not None:
                supplied_history = RunHistory.from_json(run_history.to_json())
                if (
                    restored_history is not None
                    and supplied_history.to_json() != restored_history.to_json()
                ):
                    raise ValueError(
                        "supplied history sidecar differs from checkpoint history"
                    )
                restored_history = supplied_history
            if restored_history is not None:
                last_history_tick = (
                    restored_history.records[-1].tick if restored_history.records else 0
                )
                if (
                    restored_history.run_id != checkpoint.run_id
                    or restored_history.active_scheduler != scheduler_id
                    or last_history_tick > checkpoint.tick
                ):
                    raise ValueError(
                        "run history identity, active scheduler or tick does not match checkpoint"
                    )
        except Exception as exc:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.ADAPTER_CONTRACT,
                f"checkpoint run-history validation failed: {exc}",
            ) from exc
        if config.scheduler_id not in {None, scheduler_id}:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.ADAPTER_CONTRACT,
                "restore configuration selects a different scheduler",
            )
        resolved_config = RunConfig(
            scheduler_id=scheduler_id,
            options=config.options,
            rng_seed=config.rng_seed,
            rng_seed_source=config.rng_seed_source,
            source_config_fingerprint=config.source_config_fingerprint,
            handler_versions_used=config.handler_versions_used,
        )
        fingerprint = self._fingerprint(resolved_config)
        if fingerprint is None or fingerprint != checkpoint.config_fingerprint:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.ADAPTER_CONTRACT,
                "restore configuration fingerprint does not match checkpoint",
            )
        try:
            registration = self.registry.registration(scheduler_id)
        except KeyError as exc:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.ADAPTER_CONTRACT,
                f"scheduler {scheduler_id!r} is not registered for restore",
            ) from exc
        if not registration.supports_state_import:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.ADAPTER_CONTRACT,
                f"scheduler {scheduler_id!r} does not support state import",
            )
        try:

            def reject_duplicate_manifest_keys(
                pairs: list[tuple[str, object]],
            ) -> dict[str, object]:
                result: dict[str, object] = {}
                for key, value in pairs:
                    if key in result:
                        raise ValueError(f"duplicate run manifest key: {key}")
                    result[key] = value
                return result

            manifest_raw = json.loads(
                checkpoint.run_manifest,
                object_pairs_hook=reject_duplicate_manifest_keys,
            )
            canonical_manifest = json.dumps(
                manifest_raw,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
                allow_nan=False,
            )
            if canonical_manifest != checkpoint.run_manifest:
                raise ValueError("run manifest is not canonical JSON")
            required_manifest_v1 = {
                "schema_version",
                "run_id",
                "scheduler_id",
                "config_version",
                "config_fingerprint",
                "source_config_fingerprint",
                "rng",
            }
            required_manifest_v2 = required_manifest_v1 | {"initial_scheduler_id"}
            required_manifest_v3 = required_manifest_v2 | {"handler_versions_used"}
            if not isinstance(manifest_raw, dict):
                raise ValueError("run manifest fields are invalid")
            manifest_schema = manifest_raw.get("schema_version")
            if (
                manifest_schema == "sds-run-manifest-v1"
                and set(manifest_raw) == required_manifest_v1
            ):
                initial_scheduler_id = manifest_raw["scheduler_id"]
                handler_versions_used = {}
            elif (
                manifest_schema == "sds-run-manifest-v2"
                and set(manifest_raw) == required_manifest_v2
            ):
                initial_scheduler_id = manifest_raw["initial_scheduler_id"]
                handler_versions_used = {}
                if (
                    not isinstance(initial_scheduler_id, str)
                    or not initial_scheduler_id.strip()
                ):
                    raise ValueError("initial scheduler identity is invalid")
            elif (
                manifest_schema == "sds-run-manifest-v3"
                and set(manifest_raw) == required_manifest_v3
            ):
                initial_scheduler_id = manifest_raw["initial_scheduler_id"]
                handler_versions_used = manifest_raw["handler_versions_used"]
                if (
                    not isinstance(initial_scheduler_id, str)
                    or not initial_scheduler_id.strip()
                ):
                    raise ValueError("initial scheduler identity is invalid")
                if not isinstance(handler_versions_used, dict) or any(
                    not isinstance(key, str)
                    or not key.strip()
                    or not isinstance(value, str)
                    or not value.strip()
                    for key, value in handler_versions_used.items()
                ):
                    raise ValueError("run manifest handler versions are invalid")
                if list(handler_versions_used) != sorted(handler_versions_used):
                    raise ValueError("run manifest handler versions are not sorted")
            else:
                raise ValueError("run manifest fields/schema are invalid")
            rng_raw = manifest_raw["rng"]
            if not isinstance(rng_raw, dict) or set(rng_raw) != {
                "algorithm_id",
                "algorithm_version",
                "root_seed",
                "derivation_schema_version",
                "seed_origin",
            }:
                raise ValueError("run manifest RNG descriptor is invalid")
            rng = RunRandomStreams.from_snapshot_json(checkpoint.rng_snapshot)
            descriptor = rng.descriptor
            expected_rng = {
                "algorithm_id": descriptor.algorithm_id,
                "algorithm_version": descriptor.algorithm_version,
                "root_seed": str(descriptor.root_seed),
                "derivation_schema_version": descriptor.derivation_schema_version,
                "seed_origin": descriptor.seed_origin,
            }
            if rng_raw != expected_rng:
                raise ValueError("checkpoint RNG snapshot and manifest disagree")
            if descriptor.seed_origin != resolved_config.rng_seed_source or (
                resolved_config.rng_seed_source == "caller"
                and descriptor.root_seed != resolved_config.rng_seed
            ):
                raise ValueError("checkpoint RNG seed provenance does not match config")
            if (
                manifest_raw["run_id"] != checkpoint.run_id
                or manifest_raw["scheduler_id"] != scheduler_id
                or manifest_raw["config_version"] != self.CONFIG_VERSION
                or manifest_raw["config_fingerprint"] != fingerprint
                or manifest_raw["source_config_fingerprint"]
                != resolved_config.source_config_fingerprint
                or dict(handler_versions_used)
                != dict(resolved_config.handler_versions_used)
            ):
                raise ValueError("run manifest does not match checkpoint/configuration")
            if restored_history is not None:
                first_segment = next(
                    (
                        item
                        for item in restored_history.records
                        if item.kind == "segment_started"
                    ),
                    None,
                )
                if (
                    first_segment is None
                    or first_segment.payload["scheduler_id"] != initial_scheduler_id
                ):
                    raise ValueError(
                        "run history initial scheduler does not match run manifest"
                    )
            elif initial_scheduler_id != scheduler_id:
                raise ValueError(
                    "checkpoint without history cannot validate a changed scheduler"
                )
            decoded = state_codecs.decode_components(checkpoint.model_state)
            model_state = model_state_factory(decoded)
            if model_state is None:
                raise ValueError("model_state_factory returned None")
        except Exception as exc:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.ADAPTER_CONTRACT,
                f"checkpoint validation failed: {type(exc).__name__}: {exc}",
            ) from exc

        importer_backend: SchedulerBackend | None = None
        try:
            actual_scheduler_id, importer_backend = self.registry.create_backend(
                resolved_config
            )
            if actual_scheduler_id != scheduler_id:
                raise ValueError("scheduler registry resolved a different scheduler")
            importer = getattr(importer_backend, "import_state", None)
            if not callable(importer):
                raise TypeError(
                    "scheduler advertises state import but has no import_state()"
                )
            context = RunContext(
                model_state,
                rng,
                RunHistoryRecorder(restored_history)
                if restored_history is not None
                else None,
                run_id=checkpoint.run_id,
            )
            importer_backend.initialize(context)
            importer(checkpoint.scheduler_state)
            if (
                importer_backend.failed
                or importer_backend.current_time != checkpoint.tick
            ):
                raise ValueError("restored scheduler tick/state validation failed")
            restored_manifest_schema = (
                "sds-run-manifest-v3"
                if manifest_schema == "sds-run-manifest-v3"
                else "sds-run-manifest-v2"
            )
            manifest = RunManifest(
                restored_manifest_schema,
                checkpoint.run_id,
                initial_scheduler_id,
                scheduler_id,
                manifest_raw["config_version"],
                fingerprint,
                resolved_config.source_config_fingerprint,
                descriptor,
                handler_versions_used,
            )
            record = _RunRecord(
                checkpoint.run_id,
                resolved_config,
                scheduler_id,
                importer_backend,
                context,
                manifest,
                state="paused",
                tick=checkpoint.tick,
                history=restored_history,
            )
            self._persist_history(record)
            with self._lock:
                if checkpoint.run_id in self._runs:
                    raise ValueError("a run with this checkpoint run_id already exists")
                self._runs[checkpoint.run_id] = record
            return self._publish(record)
        except Exception as exc:
            if importer_backend is not None:
                try:
                    importer_backend.close()
                except Exception:
                    pass
            raise RuntimeLifecycleError(
                RuntimeErrorCode.ADAPTER_CONTRACT,
                f"checkpoint restore failed: {type(exc).__name__}: {exc}",
            ) from exc

    def run_manifest(self, run_id: str) -> RunManifest:
        """Return immutable run provenance captured before scheduler execution."""
        return self._record(run_id).manifest

    def _record(self, run_id: str) -> _RunRecord:
        with self._lock:
            record = self._runs.get(run_id)
        if record is None:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.UNKNOWN_RUN, f"unknown run: {run_id}"
            )
        return record

    def _begin_mutation(self, record: _RunRecord) -> None:
        if not record.mutation_lock.acquire(blocking=False):
            raise RuntimeLifecycleError(
                RuntimeErrorCode.RUN_BUSY,
                "run has another mutating operation in progress",
            )

    @staticmethod
    def _require_state(record: _RunRecord, allowed: set[str], operation: str) -> None:
        if record.state not in allowed:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.INVALID_TRANSITION,
                f"cannot {operation} run in state {record.state!r}",
            )

    def start_run(self, run_id: str) -> RunSnapshot:
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            self._require_state(record, {"created"}, "start")
            record.state = "running"
            return self._publish(record)
        finally:
            record.mutation_lock.release()

    def pause_run(self, run_id: str) -> RunSnapshot:
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            self._require_state(record, {"running"}, "pause")
            record.state = "paused"
            return self._publish(record)
        finally:
            record.mutation_lock.release()

    def resume_run(self, run_id: str) -> RunSnapshot:
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            self._require_state(record, {"paused"}, "resume")
            record.state = "running"
            return self._publish(record)
        finally:
            record.mutation_lock.release()

    def advance_run(self, run_id: str, target_tick: int) -> AdvanceResult:
        if (
            isinstance(target_tick, bool)
            or not isinstance(target_tick, int)
            or target_tick < 0
        ):
            raise RuntimeLifecycleError(
                RuntimeErrorCode.INVALID_TARGET,
                "target_tick must be a non-negative integer",
            )
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            self._require_state(record, {"running"}, "advance")
            assert record.backend is not None
            current = record.backend.current_time
            if target_tick < current:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.INVALID_TARGET,
                    "target_tick cannot precede current run time",
                )
            try:
                actions = record.backend.advance_to(target_tick)
                if (
                    isinstance(actions, bool)
                    or not isinstance(actions, int)
                    or actions < 0
                ):
                    raise TypeError(
                        "adapter advance_to must return a non-negative integer action count"
                    )
                if record.backend.failed:
                    raise RuntimeError("adapter reported failed after advancement")
                status = record.backend.completion_status
                if status not in {"active", "quiescent", "completed"}:
                    raise TypeError(f"invalid adapter completion_status: {status!r}")
                record.tick = record.backend.current_time
                self._persist_history(record)
                if status == "completed":
                    record.state = "completed"
                    record.backend.close()
                    self._close_history_segment(record, "completed")
                    outcome = "completed"
                else:
                    outcome = "quiescent" if status == "quiescent" else "advanced"
                snap = self._publish(record)
                return AdvanceResult(
                    self.ADVANCE_VERSION,
                    run_id,
                    snap.revision,
                    target_tick,
                    snap.tick,
                    actions,
                    outcome,
                )
            except RuntimeLifecycleError:
                raise
            except Exception as exc:
                record.state = "failed"
                record.failure_summary = f"advancement: {type(exc).__name__}: {exc}"
                self._close_history_segment(record, "advancement_failed")
                try:
                    record.backend.close()
                except Exception as cleanup_exc:
                    record.failure_summary += (
                        f"; cleanup: {type(cleanup_exc).__name__}: {cleanup_exc}"
                    )
                self._publish(record)
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADVANCEMENT_FAILED, record.failure_summary
                ) from exc
        finally:
            record.mutation_lock.release()

    def switch_scheduler(
        self,
        run_id: str,
        target_scheduler_id: str,
        *,
        state_codecs: StateCodecRegistry | None = None,
        model_state_exporter: Callable[[object], Mapping[str, object]] | None = None,
        model_state_factory: Callable[[Mapping[str, object]], object] | None = None,
    ) -> SchedulerSwitchResult:
        """Switch at a completed safe point using staged target state and rollback.

        Cross-scheduler switching is enabled only for directed pairs with an
        evidence-backed compatibility entry and matching transfer profile.
        Model state is reconstructed into a detached target object; the source
        model and RNG remain untouched until the target passes validation.
        """
        if not isinstance(target_scheduler_id, str) or not target_scheduler_id.strip():
            raise RuntimeLifecycleError(
                RuntimeErrorCode.INVALID_TARGET,
                "target_scheduler_id must be a non-empty string",
            )
        record = self._record(run_id)
        self._begin_mutation(record)
        target_backend: SchedulerBackend | None = None
        target_preparation_started = False
        source_id = record.scheduler_id
        diagnostic = ""
        reason_code: str | None = None
        outcome = "not_assessed"
        try:
            self._require_state(record, {"created", "running", "paused"}, "switch")
            if record.history is None:
                outcome = "rejected"
                reason_code = RuntimeErrorCode.ADAPTER_CONTRACT
                diagnostic = (
                    "run history is unavailable; switching is blocked to preserve "
                    "the complete logical-run history requirement"
                )
            elif target_scheduler_id == source_id:
                outcome = "already_selected"
                diagnostic = (
                    "requested scheduler is already selected; no transfer performed"
                )
            else:
                try:
                    target_registration = self.registry.registration(
                        target_scheduler_id
                    )
                    entry = self.compatibility_matrix.get(
                        source_id, target_scheduler_id
                    )
                except (KeyError, CompatibilityMatrixError) as exc:
                    outcome = "rejected"
                    reason_code = RuntimeErrorCode.INVALID_TARGET
                    diagnostic = str(exc)
                else:
                    if entry.status == "UNSUPPORTED":
                        outcome = "unsupported"
                        reason_code = RuntimeErrorCode.SWITCH_UNSUPPORTED
                        diagnostic = entry.reason or "scheduler pair is unsupported"
                    elif entry.status == "NOT_ASSESSED":
                        outcome = "not_assessed"
                        reason_code = RuntimeErrorCode.SWITCH_NOT_ASSESSED
                        diagnostic = "directed scheduler pair has not been assessed"
                    else:
                        try:
                            profile = self.transfer_profiles.resolve(
                                source_id, target_scheduler_id
                            )
                            if profile.profile_id != entry.feature_profile or not set(
                                profile.evidence_refs
                            ).issubset(set(entry.evidence_refs)):
                                raise SchedulerTransferError(
                                    "transfer profile identity/evidence does not match "
                                    "the compatibility assessment"
                                )
                            source_registration = self.registry.registration(source_id)
                            if not source_registration.supports_state_export:
                                raise SchedulerTransferError(
                                    "source scheduler does not advertise state export"
                                )
                            if not target_registration.supports_state_import:
                                raise SchedulerTransferError(
                                    "target scheduler does not advertise state import"
                                )
                            if not isinstance(state_codecs, StateCodecRegistry):
                                raise SchedulerTransferError(
                                    "switch requires an explicit StateCodecRegistry"
                                )
                            if not callable(model_state_exporter) or not callable(
                                model_state_factory
                            ):
                                raise SchedulerTransferError(
                                    "switch requires model_state_exporter and "
                                    "model_state_factory callbacks"
                                )
                            source_backend = record.backend
                            if source_backend is None:
                                raise SchedulerTransferError(
                                    "source run has no live scheduler backend"
                                )
                            if source_backend.failed:
                                raise SchedulerTransferError(
                                    "source scheduler is failed and cannot be transferred"
                                )
                            if source_backend.current_time != record.tick:
                                raise SchedulerTransferError(
                                    "source scheduler is not at the runtime's recorded safe-point tick"
                                )
                            source_exporter = getattr(
                                source_backend, "export_state", None
                            )
                            if not callable(source_exporter):
                                raise SchedulerTransferError(
                                    "source backend does not implement export_state()"
                                )
                            target_config = RunConfig(
                                scheduler_id=target_scheduler_id,
                                options=record.config.options,
                                rng_seed=record.config.rng_seed,
                                rng_seed_source=record.config.rng_seed_source,
                                source_config_fingerprint=(
                                    record.config.source_config_fingerprint
                                ),
                                handler_versions_used=record.config.handler_versions_used,
                            )
                            target_fingerprint = self._fingerprint(target_config)
                            if target_fingerprint is None:
                                raise SchedulerTransferError(
                                    "target run configuration is not fingerprintable"
                                )
                            source_components = model_state_exporter(
                                record.context.simulation_state
                            )
                            if not isinstance(source_components, Mapping):
                                raise SchedulerTransferError(
                                    "model_state_exporter must return a mapping"
                                )
                            encoded_model = state_codecs.encode_components(
                                source_components
                            )
                            decoded_model = state_codecs.decode_components(
                                encoded_model
                            )
                            target_preparation_started = True
                            target_model = model_state_factory(decoded_model)
                            if (
                                target_model is None
                                or target_model is record.context.simulation_state
                            ):
                                raise SchedulerTransferError(
                                    "model_state_factory must return a detached model state"
                                )
                            source_rng_json = record.context.rng.to_snapshot_json()
                            target_rng = RunRandomStreams.from_snapshot_json(
                                source_rng_json
                            )
                            source_scheduler_state = source_exporter()
                            if not isinstance(source_scheduler_state, Mapping):
                                raise SchedulerTransferError(
                                    "source export_state() must return a mapping"
                                )
                            target_scheduler_state = profile.translate(
                                source_scheduler_state
                            )
                            staged_history = RunHistory.from_json(
                                record.history.to_json()
                            )
                            staged_history.record_switch_attempt(
                                record.tick,
                                source_id,
                                target_scheduler_id,
                                "switched",
                                None,
                            )
                            staged_history.end_segment(
                                source_id, record.tick, "scheduler_switch"
                            )
                            staged_history.start_segment(
                                target_scheduler_id, record.tick
                            )
                            staged_history_json = staged_history.to_json()
                            target_manifest = RunManifest(
                                "sds-run-manifest-v3",
                                record.run_id,
                                record.manifest.initial_scheduler_id,
                                target_scheduler_id,
                                self.CONFIG_VERSION,
                                target_fingerprint,
                                target_config.source_config_fingerprint,
                                target_rng.descriptor,
                                record.manifest.handler_versions_used,
                            )
                            envelope = SchedulerTransferEnvelope(
                                run_id=record.run_id,
                                source_scheduler_id=source_id,
                                target_scheduler_id=target_scheduler_id,
                                operation_revision=record.revision,
                                model_tick=record.tick,
                                capability_profile=profile.profile_id,
                                source_adapter_schema=profile.source_schema,
                                target_adapter_schema=profile.target_schema,
                                model_state=encoded_model,
                                scheduler_state=target_scheduler_state,
                                rng_snapshot=source_rng_json,
                                run_manifest=target_manifest.to_json(),
                                run_history_json=staged_history.to_json(),
                                config_fingerprint=target_fingerprint,
                            )
                            envelope = SchedulerTransferEnvelope.from_json(
                                envelope.to_json()
                            )
                            actual_target_id, target_backend = (
                                self.registry.create_backend(target_config)
                            )
                            if actual_target_id != target_scheduler_id:
                                raise SchedulerTransferError(
                                    "scheduler registry resolved a different target"
                                )
                            target_importer = getattr(
                                target_backend, "import_state", None
                            )
                            if not callable(target_importer):
                                raise SchedulerTransferError(
                                    "target backend does not implement import_state()"
                                )
                            target_context = RunContext(
                                target_model,
                                target_rng,
                                RunHistoryRecorder(staged_history),
                                run_id=record.run_id,
                            )
                            target_backend.initialize(target_context)
                            target_importer(envelope.scheduler_state)
                            if staged_history.to_json() != staged_history_json:
                                raise SchedulerTransferError(
                                    "target initialization/import mutated run history"
                                )
                            if (
                                target_backend.failed
                                or target_backend.current_time != record.tick
                                or target_backend.completion_status
                                not in {"active", "quiescent", "completed"}
                            ):
                                raise SchedulerTransferError(
                                    "target scheduler failed safe-point/tick validation"
                                )
                            target_components = model_state_exporter(target_model)
                            if not isinstance(target_components, Mapping):
                                raise SchedulerTransferError(
                                    "target model exporter did not return a mapping"
                                )
                            if (
                                state_codecs.encode_components(target_components)
                                != encoded_model
                            ):
                                raise SchedulerTransferError(
                                    "target initialization/import changed authoritative model state"
                                )
                            if target_rng.to_snapshot_json() != source_rng_json:
                                raise SchedulerTransferError(
                                    "target initialization/import consumed or changed RNG state"
                                )
                            self._persist_history_for(record, staged_history)
                            record.history = staged_history
                            record.context = target_context
                            record.backend = target_backend
                            record.scheduler_id = target_scheduler_id
                            record.config = target_config
                            record.manifest = target_manifest
                            target_backend = None
                            try:
                                source_backend.close()
                            except Exception as cleanup_exc:
                                record.state = "failed"
                                record.failure_summary = (
                                    "source scheduler cleanup after committed switch: "
                                    f"{type(cleanup_exc).__name__}: {cleanup_exc}"
                                )
                                if record.backend is not None:
                                    try:
                                        record.backend.close()
                                    except Exception as target_cleanup_exc:
                                        record.failure_summary += (
                                            "; target cleanup: "
                                            f"{type(target_cleanup_exc).__name__}: "
                                            f"{target_cleanup_exc}"
                                        )
                                    record.backend = None
                                self._close_history_segment(
                                    record, "switch_cleanup_failed"
                                )
                                outcome = "switched_cleanup_failed"
                                reason_code = RuntimeErrorCode.CLEANUP_FAILED
                                diagnostic = record.failure_summary
                            else:
                                outcome = "switched"
                                diagnostic = (
                                    "target scheduler committed after state, model, "
                                    "RNG, tick and history validation"
                                )
                        except Exception as exc:
                            if target_backend is not None:
                                try:
                                    target_backend.close()
                                except Exception as cleanup_exc:
                                    diagnostic = (
                                        f"{type(exc).__name__}: {exc}; target cleanup: "
                                        f"{type(cleanup_exc).__name__}: {cleanup_exc}"
                                    )
                                target_backend = None
                            if not diagnostic:
                                diagnostic = f"{type(exc).__name__}: {exc}"
                            outcome = (
                                "failed" if target_preparation_started else "rejected"
                            )
                            reason_code = RuntimeErrorCode.SWITCH_PREPARE_FAILED
                            failed_history = RunHistory.from_json(
                                record.history.to_json()
                            )
                            failed_history.record_switch_attempt(
                                record.tick,
                                source_id,
                                target_scheduler_id,
                                outcome,
                                reason_code,
                            )
                            try:
                                self._persist_history_for(record, failed_history)
                            except Exception as history_exc:
                                diagnostic += (
                                    f"; failure history persistence: "
                                    f"{type(history_exc).__name__}: {history_exc}"
                                )
                            record.history = failed_history
                            recorder = record.context.history_recorder
                            if recorder is not None:
                                recorder.replace_history(failed_history)
            if record.history is not None and outcome != "switched":
                if target_scheduler_id == source_id and outcome == "already_selected":
                    record.history.record_switch_attempt(
                        record.tick, source_id, target_scheduler_id, outcome, None
                    )
                    self._persist_history(record)
                elif outcome in {"not_assessed", "unsupported", "rejected"}:
                    record.history.record_switch_attempt(
                        record.tick,
                        source_id,
                        target_scheduler_id,
                        outcome,
                        reason_code,
                    )
                    self._persist_history(record)
            snapshot = record.snapshot
            if outcome != "already_selected":
                snapshot = self._publish(record)
            assert snapshot is not None
            return SchedulerSwitchResult(
                self.SWITCH_RESULT_VERSION,
                run_id,
                snapshot.revision,
                source_id,
                target_scheduler_id,
                outcome,
                record.scheduler_id,
                record.tick,
                reason_code,
                diagnostic,
            )
        finally:
            if target_backend is not None:
                try:
                    target_backend.close()
                except Exception:
                    pass
            record.mutation_lock.release()

    def stop_run(self, run_id: str) -> RunSnapshot:
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            self._require_state(record, {"created", "running", "paused"}, "stop")
            try:
                if record.backend is not None:
                    record.backend.close()
            except Exception as exc:
                record.state = "failed"
                record.failure_summary = f"cleanup: {type(exc).__name__}: {exc}"
                self._publish(record)
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CLEANUP_FAILED, record.failure_summary
                ) from exc
            record.state = "stopped"
            self._close_history_segment(record, "stopped")
            return self._publish(record)
        finally:
            record.mutation_lock.release()

    def run_history_json(self, run_id: str) -> str:
        """Return the complete persisted/in-memory history for a run.

        Restored checkpoints created before history was part of the checkpoint
        contract deliberately report history unavailable rather than fabricate
        an incomplete history and present it as complete.
        """
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            if record.history is None:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    "run history is unavailable: checkpoint did not carry history",
                )
            self._persist_history(record)
            return record.history.to_json()
        finally:
            record.mutation_lock.release()

    def record_model_event(
        self, run_id: str, event_type: str, data: Mapping[str, object]
    ) -> None:
        """Append a model-visible event between completed runtime advances."""
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            if record.history is None or record.state in self.TERMINAL:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    "model event cannot be recorded for this run state/history",
                )
            try:
                record.history.record_model_event(record.tick, event_type, dict(data))
                self._persist_history(record)
            except (RunHistoryError, OSError) as exc:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    f"model event history append failed: {exc}",
                ) from exc
        finally:
            record.mutation_lock.release()

    def record_observation(
        self, run_id: str, observation_type: str, data: Mapping[str, object]
    ) -> None:
        """Append a model observation between completed runtime advances."""
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            if record.history is None or record.state in self.TERMINAL:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    "observation cannot be recorded for this run state/history",
                )
            try:
                record.history.record_observation(
                    record.tick, observation_type, dict(data)
                )
                self._persist_history(record)
            except (RunHistoryError, OSError) as exc:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.ADAPTER_CONTRACT,
                    f"observation history append failed: {exc}",
                ) from exc
        finally:
            record.mutation_lock.release()

    def inspect_run(self, run_id: str) -> RunSnapshot:
        record = self._record(run_id)
        assert record.snapshot is not None
        return record.snapshot

    def get_run(self, run_id: str) -> RunSnapshot:
        """Compatibility name; returns a snapshot, never a mutable run object."""
        return self.inspect_run(run_id)

    def list_runs(self) -> tuple[RunSnapshot, ...]:
        with self._lock:
            records = tuple(self._runs.values())
        return tuple(
            record.snapshot for record in records if record.snapshot is not None
        )

    def active_runs(self) -> tuple[RunSnapshot, ...]:
        """Return non-terminal published snapshots (legacy discovery name)."""
        return tuple(
            item for item in self.list_runs() if item.state not in self.TERMINAL
        )
