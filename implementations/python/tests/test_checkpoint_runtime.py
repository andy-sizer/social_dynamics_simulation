"""Runtime checkpoint protocol and safe-point integration tests."""

from copy import deepcopy

import pytest

from checkpointing import CheckpointEnvelope
from scheduler_runtime import (
    RunConfig,
    RuntimeErrorCode,
    RuntimeLifecycleError,
    SchedulerRegistration,
    SchedulerRegistry,
    SchedulerRuntime,
)


class ModelCodec:
    model_id = "toy-model"
    model_version = "1"
    state_schema_version = "toy-state-v1"

    def encode_state(self, state):
        return deepcopy(state)

    def decode_state(self, payload):
        return deepcopy(payload)


class CheckpointBackend:
    checkpoint_implementation_version = "1.0"
    checkpoint_state_schema_version = "toy-scheduler-state-v1"

    def __init__(self):
        self.tick = 0
        self.closed = False
        self.initialized = False

    def initialize(self, context):
        self.initialized = True

    def advance_to(self, horizon):
        self.tick = horizon
        return 1

    @property
    def current_time(self):
        return self.tick

    @property
    def failed(self):
        return False

    @property
    def completion_status(self):
        return "active"

    def close(self):
        self.closed = True

    def export_checkpoint_state(self):
        return {"tick": self.tick, "pending": ["next-event"]}

    def restore_checkpoint_state(self, context, payload):
        self.tick = payload["tick"]
        self.pending = list(payload["pending"])


def make_runtime(backend):
    registry = SchedulerRegistry(default_scheduler_id="checkpoint_test")
    registry.register(
        SchedulerRegistration(
            scheduler_id="checkpoint_test",
            factory=lambda config: backend,
            description="Checkpoint-capable test backend",
            supports_state_export=True,
            supports_state_import=True,
        ),
        make_default=True,
    )
    return SchedulerRuntime(registry)


def test_runtime_checkpoint_and_restore_preserve_model_scheduler_and_rng():
    original_backend = CheckpointBackend()
    original = make_runtime(original_backend)
    initial = {"population": 9, "resources": [4, 5]}
    created = original.create_run(RunConfig(rng_seed=987654321), initial_state=initial)
    original.start_run(created.run_id)
    original.advance_run(created.run_id, 12)
    context = original._record(created.run_id).context
    stream = context.rng.stream("resources", 9)
    [stream.next_uint64() for _ in range(3)]
    expected_rng = context.rng.to_snapshot_json()

    checkpoint = original.create_checkpoint(created.run_id, ModelCodec())
    expected_next = stream.next_uint64()
    assert isinstance(checkpoint, CheckpointEnvelope)
    assert checkpoint.payload["tick"] == 12
    assert checkpoint.payload["model"]["state"] == initial
    assert checkpoint.payload["rng_snapshot"] == __import__("json").loads(expected_rng)

    restored_backend = CheckpointBackend()
    restored = make_runtime(restored_backend)
    snapshot = restored.restore_checkpoint(checkpoint, ModelCodec())

    assert snapshot.run_id == created.run_id
    assert snapshot.state == "paused"
    assert snapshot.tick == 12
    assert restored_backend.tick == 12
    assert not restored_backend.initialized
    restored_context = restored._record(snapshot.run_id).context
    assert restored_context.simulation_state == initial
    assert restored_context.rng.stream("resources", 9).next_uint64() == expected_next
    provenance = restored.recovery_provenance(snapshot.run_id)
    assert provenance.source_checkpoint_id == checkpoint.checkpoint_id
    assert provenance.recovery_instance_id
    assert provenance.recovery_instance_id != snapshot.run_id


def test_checkpoint_rejects_scheduler_without_declared_export_import_support():
    backend = CheckpointBackend()
    registry = SchedulerRegistry(default_scheduler_id="unsupported")
    registry.register(
        SchedulerRegistration(
            "unsupported", lambda config: backend, "unsupported scheduler"
        ),
        make_default=True,
    )
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(RunConfig(rng_seed=1))
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)

    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.create_checkpoint(created.run_id, ModelCodec())
    assert error.value.code == RuntimeErrorCode.CHECKPOINT_UNSUPPORTED


def test_checkpoint_export_that_consumes_rng_is_rejected():
    class BadBackend(CheckpointBackend):
        def initialize(self, context):
            self.context = context

        def export_checkpoint_state(self):
            self.context.rng.stream("bad_export").next_uint64()
            return super().export_checkpoint_state()

    backend = BadBackend()
    runtime = make_runtime(backend)
    created = runtime.create_run(RunConfig(rng_seed=1))
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)

    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.create_checkpoint(created.run_id, ModelCodec())
    assert error.value.code == RuntimeErrorCode.CHECKPOINT_INVALID


def test_restore_rejects_model_codec_mismatch_before_publishing_run():
    backend = CheckpointBackend()
    runtime = make_runtime(backend)
    created = runtime.create_run(RunConfig(rng_seed=7), initial_state={"x": 1})
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)
    checkpoint = runtime.create_checkpoint(created.run_id, ModelCodec())

    class WrongCodec(ModelCodec):
        model_version = "2"

    restored = make_runtime(CheckpointBackend())
    with pytest.raises(RuntimeLifecycleError) as error:
        restored.restore_checkpoint(checkpoint, WrongCodec())
    assert error.value.code == RuntimeErrorCode.CHECKPOINT_INCOMPATIBLE
    assert restored.list_runs() == ()



def test_checkpoint_before_first_completed_advance_is_not_a_safe_point():
    backend = CheckpointBackend()
    runtime = make_runtime(backend)
    created = runtime.create_run(RunConfig(rng_seed=3))
    runtime.start_run(created.run_id)

    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.create_checkpoint(created.run_id, ModelCodec())
    assert error.value.code == RuntimeErrorCode.CHECKPOINT_NOT_SAFE


def test_checkpoint_capture_is_rejected_while_run_is_mutating():
    from threading import Event, Thread

    entered, release = Event(), Event()

    class BlockingBackend(CheckpointBackend):
        def advance_to(self, horizon):
            entered.set()
            assert release.wait(3)
            return super().advance_to(horizon)

    backend = BlockingBackend()
    runtime = make_runtime(backend)
    created = runtime.create_run(RunConfig(rng_seed=4))
    runtime.start_run(created.run_id)
    thread = Thread(target=lambda: runtime.advance_run(created.run_id, 5))
    thread.start()
    assert entered.wait(2)
    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.create_checkpoint(created.run_id, ModelCodec())
    assert error.value.code == RuntimeErrorCode.RUN_BUSY
    release.set()
    thread.join(3)
    assert not thread.is_alive()
