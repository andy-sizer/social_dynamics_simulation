"""Runtime-owned lifecycle for independent scheduler-backed simulation runs.

Public methods return immutable detached snapshots and results. Mutable model
state and scheduler adapters remain private to the runtime.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from threading import Lock, RLock
from types import MappingProxyType
from typing import Protocol, runtime_checkable
from uuid import uuid4

from checkpointing import CheckpointEnvelope, CheckpointStore, new_checkpoint_id
from run_rng import RNGDescriptor, RNGSnapshot, RunRandomStreams


@dataclass(frozen=True, slots=True)
class RunConfig:
    """Configuration supplied when a simulation run is created."""

    scheduler_id: str | None = None
    options: Mapping[str, object] = field(default_factory=dict)
    rng_seed: int | None = None
    rng_seed_source: str = "caller"
    source_config_fingerprint: str | None = None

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


@dataclass(frozen=True, slots=True)
class RunManifest:
    """Immutable reproducibility metadata captured before the first RNG draw."""

    schema_version: str
    run_id: str
    scheduler_id: str
    config_version: str
    config_fingerprint: str | None
    source_config_fingerprint: str | None
    rng_descriptor: RNGDescriptor

    def to_json(self) -> str:
        """Return canonical JSON with the exact root seed and its provenance."""
        payload = {
            "schema_version": self.schema_version,
            "run_id": self.run_id,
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
    CHECKPOINT_UNSUPPORTED = "CHECKPOINT_UNSUPPORTED"
    CHECKPOINT_INVALID = "CHECKPOINT_INVALID"
    CHECKPOINT_INCOMPATIBLE = "CHECKPOINT_INCOMPATIBLE"
    CHECKPOINT_NOT_SAFE = "CHECKPOINT_NOT_SAFE"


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




@runtime_checkable
class ModelCheckpointCodec(Protocol):
    """Explicit model-owned codec for detached checkpoint state."""

    model_id: str
    model_version: str
    state_schema_version: str

    def encode_state(self, simulation_state: object) -> object: ...
    def decode_state(self, payload: object) -> object: ...


@dataclass(frozen=True, slots=True)
class RecoveryProvenance:
    """Identity of a restored runtime instance and its immutable source checkpoint."""

    recovery_instance_id: str
    source_checkpoint_id: str


@dataclass(slots=True)
class _RunRecord:
    run_id: str
    config: RunConfig
    scheduler_id: str
    backend: SchedulerBackend | None
    context: RunContext
    manifest: RunManifest
    state: str = "created"
    revision: int = 0
    failure_summary: str | None = None
    tick: int = 0
    mutation_lock: Lock = field(default_factory=Lock)
    snapshot: RunSnapshot | None = None
    recovery_instance_id: str | None = None
    source_checkpoint_id: str | None = None
    checkpoint_safe: bool = False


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
    TERMINAL = frozenset({"stopped", "completed", "failed"})

    def __init__(self, registry: SchedulerRegistry) -> None:
        if not isinstance(registry, SchedulerRegistry):
            raise TypeError("registry must be a SchedulerRegistry")
        self.registry = registry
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
                },
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("utf-8")
        except (TypeError, ValueError):
            return None
        return hashlib.sha256(encoded).hexdigest()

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
        )
        rng = (
            RunRandomStreams(resolved.rng_seed)
            if resolved.rng_seed_source == "caller"
            else RunRandomStreams.from_entropy()
        )
        run_id = str(uuid4())
        fingerprint = self._fingerprint(resolved)
        manifest = RunManifest(
            "sds-run-manifest-v1",
            run_id,
            scheduler_id,
            self.CONFIG_VERSION,
            fingerprint,
            resolved.source_config_fingerprint,
            rng.descriptor,
        )
        context = RunContext(initial_state, rng)
        record = _RunRecord(run_id, resolved, scheduler_id, backend, context, manifest)
        with self._lock:
            self._runs[record.run_id] = record
        try:
            backend.initialize(context)
        except Exception as exc:
            record.state = "failed"
            record.failure_summary = f"initialization: {type(exc).__name__}: {exc}"
            try:
                backend.close()
            except Exception as cleanup_exc:
                record.failure_summary += (
                    f"; cleanup: {type(cleanup_exc).__name__}: {cleanup_exc}"
                )
            return self._publish(record)
        return self._publish(record)

    def run_manifest(self, run_id: str) -> RunManifest:
        """Return immutable run provenance captured before scheduler execution."""
        return self._record(run_id).manifest

    def create_checkpoint(
        self,
        run_id: str,
        model_codec: ModelCheckpointCodec,
        *,
        store: CheckpointStore | None = None,
    ) -> CheckpointEnvelope:
        """Capture a detached checkpoint at an idle, completed runtime boundary.

        A backend must explicitly implement export_checkpoint_state and expose
        checkpoint_implementation_version and checkpoint_state_schema_version.
        The model codec owns the domain-state representation.
        """
        if not isinstance(model_codec, ModelCheckpointCodec):
            raise TypeError("model_codec must implement the model checkpoint codec")
        record = self._record(run_id)
        self._begin_mutation(record)
        try:
            self._require_state(record, {"running", "paused"}, "checkpoint")
            if not record.checkpoint_safe:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_NOT_SAFE,
                    "checkpoint capture is allowed only after a completed advance_run boundary",
                )
            backend = record.backend
            if backend is None:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_UNSUPPORTED,
                    "run has no live scheduler backend to checkpoint",
                )
            registration = next(
                (
                    item
                    for item in self.registry.available_schedulers()
                    if item.scheduler_id == record.scheduler_id
                ),
                None,
            )
            if registration is None or not (
                registration.supports_state_export
                and registration.supports_state_import
            ):
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_UNSUPPORTED,
                    f"scheduler {record.scheduler_id!r} does not advertise checkpoint export/import",
                )
            export_state = getattr(backend, "export_checkpoint_state", None)
            implementation_version = getattr(
                backend, "checkpoint_implementation_version", None
            )
            state_schema_version = getattr(
                backend, "checkpoint_state_schema_version", None
            )
            if not callable(export_state) or not all(
                isinstance(value, str) and value
                for value in (implementation_version, state_schema_version)
            ):
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_UNSUPPORTED,
                    "scheduler backend does not implement the explicit checkpoint-state protocol",
                )
            before_rng = record.context.rng.snapshot()
            model_state = model_codec.encode_state(record.context.simulation_state)
            try:
                scheduler_state = export_state()
            except NotImplementedError as exc:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_UNSUPPORTED, str(exc)
                ) from exc
            after_rng = record.context.rng.snapshot()
            if before_rng != after_rng:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_INVALID,
                    "checkpoint export consumed or changed run RNG state",
                )
            if not isinstance(scheduler_state, Mapping):
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_INVALID,
                    "scheduler checkpoint state must be a JSON object",
                )
            tick = backend.current_time
            if type(tick) is not int or tick < 0:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_INVALID,
                    "scheduler current_time must be a non-negative integer",
                )
            payload = {
                "schema_version": "sds-v3-checkpoint-v1",
                "checkpoint_id": new_checkpoint_id(),
                "run_id": record.run_id,
                "revision": record.revision,
                "tick": tick,
                "scheduler": {
                    "id": record.scheduler_id,
                    "implementation_version": implementation_version,
                    "state_schema_version": state_schema_version,
                    "state": dict(scheduler_state),
                },
                "model": {
                    "id": model_codec.model_id,
                    "version": model_codec.model_version,
                    "state_schema_version": model_codec.state_schema_version,
                    "state": model_state,
                },
                "config": {
                    "scheduler_id": record.scheduler_id,
                    "options": dict(record.config.options),
                    "rng_seed": (
                        str(record.config.rng_seed)
                        if record.config.rng_seed is not None
                        else None
                    ),
                    "rng_seed_source": record.config.rng_seed_source,
                    "source_config_fingerprint": record.config.source_config_fingerprint,
                },
                "manifest": json.loads(record.manifest.to_json()),
                "rng_snapshot": json.loads(record.context.rng.to_snapshot_json()),
                "producer_cursors": {},
                "external_inputs": {},
            }
            try:
                envelope = CheckpointEnvelope.create(payload)
            except (TypeError, ValueError) as exc:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_INVALID,
                    f"checkpoint payload validation failed: {exc}",
                ) from exc
            if store is not None:
                writer = getattr(store, "write_atomic", None)
                if not callable(writer):
                    raise TypeError(
                        "store must implement write_atomic(checkpoint_id, bytes)"
                    )
                writer(envelope.checkpoint_id, envelope.to_bytes())
            return envelope
        finally:
            record.mutation_lock.release()

    def restore_checkpoint(
        self,
        checkpoint: CheckpointEnvelope,
        model_codec: ModelCheckpointCodec,
    ) -> RunSnapshot:
        """Restore into a new runtime instance without initialising or advancing it.

        The backend must implement restore_checkpoint_state(context, payload).
        The restored run is published paused and retains its logical run ID.
        """
        if not isinstance(checkpoint, CheckpointEnvelope):
            raise TypeError("checkpoint must be a CheckpointEnvelope")
        if not isinstance(model_codec, ModelCheckpointCodec):
            raise TypeError("model_codec must implement the model checkpoint codec")
        payload = checkpoint.payload
        model = payload["model"]
        scheduler = payload["scheduler"]
        config_payload = payload["config"]
        manifest_payload = payload["manifest"]
        rng_payload = payload["rng_snapshot"]
        if (
            model["id"] != model_codec.model_id
            or model["version"] != model_codec.model_version
            or model["state_schema_version"] != model_codec.state_schema_version
        ):
            raise RuntimeLifecycleError(
                RuntimeErrorCode.CHECKPOINT_INCOMPATIBLE,
                "checkpoint model identity or state schema does not match the supplied codec",
            )
        if not isinstance(rng_payload, dict):
            raise RuntimeLifecycleError(
                RuntimeErrorCode.CHECKPOINT_INVALID, "RNG snapshot payload is invalid"
            )
        if (
            manifest_payload.get("run_id") != payload["run_id"]
            or manifest_payload.get("scheduler_id") != scheduler["id"]
            or config_payload.get("scheduler_id") != scheduler["id"]
            or config_payload.get("rng_seed_source") not in {"caller", "os_entropy"}
        ):
            raise RuntimeLifecycleError(
                RuntimeErrorCode.CHECKPOINT_INVALID,
                "checkpoint run, scheduler, or seed provenance fields are inconsistent",
            )
        try:
            rng_snapshot = RNGSnapshot.from_json(
                json.dumps(rng_payload, sort_keys=True, separators=(",", ":"))
            )
            rng = RunRandomStreams(rng_snapshot.descriptor.root_seed)
            rng._descriptor = rng_snapshot.descriptor
            rng.restore(rng_snapshot)
            root_seed = rng_snapshot.descriptor.root_seed
            seed_source = rng_snapshot.descriptor.seed_origin
            if seed_source != config_payload["rng_seed_source"]:
                raise ValueError(
                    "RNG descriptor seed origin does not match run configuration"
                )
            expected_seed = str(root_seed) if seed_source == "caller" else None
            if config_payload["rng_seed"] != expected_seed:
                raise ValueError("RNG root seed does not match run configuration")
            config = RunConfig(
                scheduler_id=scheduler["id"],
                options=config_payload["options"],
                rng_seed=root_seed if seed_source == "caller" else None,
                rng_seed_source=seed_source,
                source_config_fingerprint=config_payload["source_config_fingerprint"],
            )
            manifest_rng = manifest_payload.get("rng")
            if not isinstance(manifest_rng, dict) or manifest_rng != {
                "algorithm_id": rng_snapshot.descriptor.algorithm_id,
                "algorithm_version": rng_snapshot.descriptor.algorithm_version,
                "root_seed": str(rng_snapshot.descriptor.root_seed),
                "derivation_schema_version": (
                    rng_snapshot.descriptor.derivation_schema_version
                ),
                "seed_origin": rng_snapshot.descriptor.seed_origin,
            }:
                raise ValueError(
                    "run manifest RNG provenance does not match RNG snapshot"
                )
            model_state = model_codec.decode_state(model["state"])
        except Exception as exc:
            raise RuntimeLifecycleError(
                RuntimeErrorCode.CHECKPOINT_INVALID,
                f"checkpoint preflight or model reconstruction failed: {exc}",
            ) from exc
        registration = next(
            (
                item
                for item in self.registry.available_schedulers()
                if item.scheduler_id == scheduler["id"]
            ),
            None,
        )
        if registration is None or not (
            registration.supports_state_export and registration.supports_state_import
        ):
            raise RuntimeLifecycleError(
                RuntimeErrorCode.CHECKPOINT_UNSUPPORTED,
                f"scheduler {scheduler['id']!r} does not support checkpoint restoration",
            )
        scheduler_id, backend = self.registry.create_backend(config)
        if scheduler_id != scheduler["id"]:
            try:
                backend.close()
            finally:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_INCOMPATIBLE,
                    "checkpoint scheduler identity does not match the selected backend",
                )
        restore_state = getattr(backend, "restore_checkpoint_state", None)
        implementation_version = getattr(
            backend, "checkpoint_implementation_version", None
        )
        state_schema_version = getattr(
            backend, "checkpoint_state_schema_version", None
        )
        if not callable(restore_state) or (
            implementation_version != scheduler["implementation_version"]
            or state_schema_version != scheduler["state_schema_version"]
        ):
            try:
                backend.close()
            finally:
                raise RuntimeLifecycleError(
                    RuntimeErrorCode.CHECKPOINT_INCOMPATIBLE,
                    "scheduler checkpoint protocol or implementation version mismatch",
                )
        context = RunContext(model_state, rng)
        rng_before = rng.snapshot()
        try:
            restore_state(context, scheduler["state"])
            if rng.snapshot() != rng_before:
                raise RuntimeError(
                    "scheduler restoration consumed or changed RNG state"
                )
            if backend.current_time != payload["tick"]:
                raise RuntimeError(
                    "restored scheduler time does not match checkpoint tick"
                )
            if backend.failed:
                raise RuntimeError("restored scheduler reports failed state")
            manifest_rng = rng_snapshot.descriptor
            manifest = RunManifest(
                manifest_payload["schema_version"],
                manifest_payload["run_id"],
                manifest_payload["scheduler_id"],
                manifest_payload["config_version"],
                manifest_payload["config_fingerprint"],
                manifest_payload["source_config_fingerprint"],
                manifest_rng,
            )
            run_id = payload["run_id"]
            with self._lock:
                if run_id in self._runs:
                    raise RuntimeLifecycleError(
                        RuntimeErrorCode.CHECKPOINT_INVALID,
                        f"logical run ID already exists in this runtime: {run_id}",
                    )
                record = _RunRecord(
                    run_id,
                    config,
                    scheduler_id,
                    backend,
                    context,
                    manifest,
                    state="paused",
                    revision=payload["revision"],
                    tick=payload["tick"],
                    recovery_instance_id=str(uuid4()),
                    source_checkpoint_id=checkpoint.checkpoint_id,
                    checkpoint_safe=True,
                )
                self._runs[run_id] = record
            return self._publish(record)
        except Exception as exc:
            try:
                backend.close()
            except Exception:
                pass
            if isinstance(exc, RuntimeLifecycleError):
                raise
            code = (
                RuntimeErrorCode.CHECKPOINT_UNSUPPORTED
                if isinstance(exc, NotImplementedError)
                else RuntimeErrorCode.CHECKPOINT_INVALID
            )
            raise RuntimeLifecycleError(
                code, f"checkpoint restoration failed: {exc}"
            ) from exc

    def recovery_provenance(self, run_id: str) -> RecoveryProvenance | None:
        """Return recovery identity for restored runs; None for original runs."""
        record = self._record(run_id)
        if record.recovery_instance_id is None or record.source_checkpoint_id is None:
            return None
        return RecoveryProvenance(
            record.recovery_instance_id, record.source_checkpoint_id
        )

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
                record.checkpoint_safe = True
                if status == "completed":
                    record.state = "completed"
                    record.backend.close()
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
            return self._publish(record)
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
