# ruff: noqa: I001
"""Contract tests for runtime-owned lifecycle and detached run inspection."""

import json
from dataclasses import replace
from threading import Event, Thread

import pytest

from social_dynamics_simulation.core.history.records import RunHistory
from social_dynamics_simulation.core.persistence.checkpointing import StateCodecRegistry
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    RuntimeErrorCode,
    RuntimeLifecycleError,
    SchedulerBackend,
    SchedulerRegistration,
    SchedulerRegistry,
    SchedulerRuntime,
)


pytestmark = pytest.mark.fast


class FakeBackend:
    def __init__(
        self, label="fake", *, block=None, fail=False, close_fail=False, init_fail=False
    ):
        self.label = label
        self.initialized_with = None
        self.tick = 0
        self.closed = False
        self.block = block
        self.fail = fail
        self.close_fail = close_fail
        self.init_fail = init_fail

    def initialize(self, simulation_state):
        self.initialized_with = simulation_state
        if self.init_fail:
            raise LookupError("initialization exploded")

    def advance_to(self, horizon):
        if self.block is not None:
            self.block[0].set()
            assert self.block[1].wait(3)
        if self.fail:
            raise LookupError("advance exploded")
        actions = horizon - self.tick
        self.tick = horizon
        return actions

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
        if self.close_fail:
            raise OSError("close exploded")
        self.closed = True


def registration(scheduler_id="alpha", *, factory=None, capabilities=()):
    return SchedulerRegistration(
        scheduler_id=scheduler_id,
        factory=factory or (lambda config: FakeBackend(scheduler_id)),
        description=f"{scheduler_id} test backend",
        capabilities=frozenset(capabilities),
    )


def make_runtime(*registrations):
    registry = SchedulerRegistry(default_scheduler_id=registrations[0].scheduler_id)
    for item in registrations:
        registry.register(
            item, make_default=item.scheduler_id == registrations[0].scheduler_id
        )
    return SchedulerRuntime(registry)


def test_registry_registers_and_discovers_executable_schedulers():
    registry = SchedulerRegistry()
    registry.register(registration("alpha"), make_default=True)
    registry.register(registration("beta", capabilities=("irregular-events",)))
    discovered = registry.available_schedulers()
    assert [item.scheduler_id for item in discovered] == ["alpha", "beta"]
    assert discovered[0].is_default and not discovered[1].is_default
    assert discovered[1].capabilities == frozenset({"irregular-events"})


def test_duplicate_registration_is_rejected():
    registry = SchedulerRegistry()
    registry.register(registration())
    with pytest.raises(ValueError, match="already registered"):
        registry.register(registration())


def test_default_can_be_changed_only_to_registered_scheduler():
    registry = SchedulerRegistry()
    registry.register(registration(), make_default=True)
    registry.register(registration("beta"))
    registry.set_default("beta")
    assert registry.default_scheduler_id == "beta"
    with pytest.raises(KeyError, match="unknown scheduler"):
        registry.set_default("missing")


def test_create_run_initializes_but_does_not_advance_and_returns_detached_snapshot():
    backend = FakeBackend()
    runtime = make_runtime(registration(factory=lambda config: backend))
    state = {"tick": 0}
    snapshot = runtime.create_run(RunConfig(rng_seed=123456789), initial_state=state)
    assert snapshot.state == "created"
    assert snapshot.tick == 0
    assert backend.initialized_with.simulation_state is state
    assert backend.initialized_with.rng.descriptor.root_seed == 123456789
    assert backend.initialized_with.rng.snapshot().streams == ()
    assert snapshot.rng_algorithm_id == "philox4x64"
    assert snapshot.rng_algorithm_version == "10"
    assert snapshot.rng_derivation_schema_version == "v1"
    assert snapshot.rng_seed_origin == "caller"
    manifest = runtime.run_manifest(snapshot.run_id)
    assert manifest.rng_descriptor.root_seed == 123456789
    assert manifest.rng_descriptor.seed_origin == "caller"
    assert '"root_seed":"123456789"' in manifest.to_json()
    assert not hasattr(snapshot, "scheduler")
    assert not hasattr(snapshot, "simulation_state")
    assert snapshot.config_version == "runtime-config-v2"
    assert snapshot.config_fingerprint


def test_create_start_and_advance_are_distinct_operations():
    runtime = make_runtime(registration())
    created = runtime.create_run(RunConfig(rng_seed=123456789))
    assert created.state == "created" and created.tick == 0
    running = runtime.start_run(created.run_id)
    assert running.state == "running" and running.tick == 0
    result = runtime.advance_run(created.run_id, 5)
    assert result.requested_target_tick == 5
    assert result.resulting_tick == 5
    assert result.scheduler_actions_executed == 5
    assert result.outcome == "advanced"
    assert runtime.inspect_run(created.run_id).tick == 5


def test_transition_matrix_and_terminal_states_are_enforced():
    runtime = make_runtime(registration())
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.pause_run(snap.run_id)
    assert err.value.code == RuntimeErrorCode.INVALID_TRANSITION
    runtime.start_run(snap.run_id)
    paused = runtime.pause_run(snap.run_id)
    assert paused.state == "paused"
    resumed = runtime.resume_run(snap.run_id)
    assert resumed.state == "running"
    stopped = runtime.stop_run(snap.run_id)
    assert stopped.state == "stopped"
    assert stopped.tick == 0
    for operation in (
        runtime.start_run,
        runtime.pause_run,
        runtime.resume_run,
        runtime.stop_run,
    ):
        with pytest.raises(RuntimeLifecycleError):
            operation(snap.run_id)


def test_paused_run_cannot_advance_and_can_resume():
    runtime = make_runtime(registration())
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(snap.run_id)
    runtime.pause_run(snap.run_id)
    with pytest.raises(RuntimeLifecycleError):
        runtime.advance_run(snap.run_id, 1)
    assert runtime.resume_run(snap.run_id).state == "running"


@pytest.mark.parametrize("target", [-1, True, 1.0, "2"])
def test_invalid_target_ticks_are_rejected(target):
    runtime = make_runtime(registration())
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(snap.run_id)
    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.advance_run(snap.run_id, target)
    assert err.value.code == RuntimeErrorCode.INVALID_TARGET


def test_backwards_target_is_rejected_without_failing_the_run():
    runtime = make_runtime(registration())
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(snap.run_id)
    runtime.advance_run(snap.run_id, 4)
    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.advance_run(snap.run_id, 3)
    assert err.value.code == RuntimeErrorCode.INVALID_TARGET
    assert runtime.inspect_run(snap.run_id).state == "running"


def test_unknown_run_has_stable_error_code():
    runtime = make_runtime(registration())
    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.inspect_run("missing")
    assert err.value.code == RuntimeErrorCode.UNKNOWN_RUN


def test_run_options_are_read_only_and_fingerprint_is_available():
    runtime = make_runtime(registration())
    options = {"mode": "test"}
    snap = runtime.create_run(RunConfig(options=options, rng_seed=123456789))
    options["mode"] = "changed"
    with pytest.raises((AttributeError, TypeError)):
        snap.config_fingerprint = "bad"
    assert (
        runtime.inspect_run(snap.run_id).config_fingerprint == snap.config_fingerprint
    )


def test_factory_must_return_a_lifecycle_backend():
    registry = SchedulerRegistry(default_scheduler_id="invalid")
    registry.register(registration("invalid", factory=lambda config: object()))
    with pytest.raises(TypeError, match="lifecycle SchedulerBackend"):
        SchedulerRuntime(registry).create_run(RunConfig(rng_seed=123456789))


def test_backend_protocol_is_runtime_checkable():
    assert isinstance(FakeBackend(), SchedulerBackend)


def test_initialization_failure_is_published_as_failed_and_cleanup_attempted():
    backend = FakeBackend(init_fail=True)
    runtime = make_runtime(registration(factory=lambda config: backend))
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    assert snap.state == "failed"
    assert "initialization exploded" in snap.failure_summary
    assert backend.closed


def test_advance_failure_is_terminal_and_cleanup_is_attempted():
    backend = FakeBackend(fail=True)
    runtime = make_runtime(registration(factory=lambda config: backend))
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(snap.run_id)
    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.advance_run(snap.run_id, 2)
    assert err.value.code == RuntimeErrorCode.ADVANCEMENT_FAILED
    assert runtime.inspect_run(snap.run_id).state == "failed"
    assert backend.closed


def test_cleanup_failure_during_stop_marks_run_failed():
    backend = FakeBackend(close_fail=True)
    runtime = make_runtime(registration(factory=lambda config: backend))
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.stop_run(snap.run_id)
    assert err.value.code == RuntimeErrorCode.CLEANUP_FAILED
    assert runtime.inspect_run(snap.run_id).state == "failed"


def test_concurrent_mutating_operation_is_rejected_as_run_busy():
    entered, release = Event(), Event()
    backend = FakeBackend(block=(entered, release))
    runtime = make_runtime(registration(factory=lambda config: backend))
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(snap.run_id)
    thread = Thread(target=lambda: runtime.advance_run(snap.run_id, 2))
    thread.start()
    assert entered.wait(2)
    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.pause_run(snap.run_id)
    assert err.value.code == RuntimeErrorCode.RUN_BUSY
    assert runtime.inspect_run(snap.run_id).state == "running"
    release.set()
    thread.join(3)
    assert not thread.is_alive()


def test_snapshots_are_immutable_and_list_runs_returns_snapshots_only():
    runtime = make_runtime(registration())
    first = runtime.create_run(RunConfig(rng_seed=123456789))
    second = runtime.create_run(RunConfig(rng_seed=123456789))
    assert first.run_id != second.run_id
    assert len(runtime.list_runs()) == 2
    assert runtime.get_run(first.run_id) == first
    with pytest.raises((AttributeError, TypeError)):
        first.state = "running"


def test_empty_event_queue_is_not_a_runtime_completion_signal():
    class QuiescentBackend(FakeBackend):
        @property
        def completion_status(self):
            return "quiescent"

    runtime = make_runtime(registration(factory=lambda config: QuiescentBackend()))
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(snap.run_id)
    result = runtime.advance_run(snap.run_id, 1)
    assert result.outcome == "quiescent"
    assert runtime.inspect_run(snap.run_id).state == "running"


def test_explicit_completion_transitions_to_completed_and_closes_backend():
    class CompleteBackend(FakeBackend):
        @property
        def completion_status(self):
            return "completed"

    backend = CompleteBackend()
    runtime = make_runtime(registration(factory=lambda config: backend))
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(snap.run_id)
    result = runtime.advance_run(snap.run_id, 1)
    assert result.outcome == "completed"
    assert runtime.inspect_run(snap.run_id).state == "completed"
    assert backend.closed


def test_active_runs_excludes_terminal_runs():
    runtime = make_runtime(registration())
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.stop_run(snap.run_id)
    assert runtime.active_runs() == ()


def test_failure_summary_preserves_primary_and_secondary_cleanup_errors():
    backend = FakeBackend(fail=True, close_fail=True)
    runtime = make_runtime(registration(factory=lambda config: backend))
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(snap.run_id)
    with pytest.raises(RuntimeLifecycleError):
        runtime.advance_run(snap.run_id, 1)
    summary = runtime.inspect_run(snap.run_id).failure_summary
    assert "advance exploded" in summary
    assert "close exploded" in summary


def test_independent_run_can_advance_while_another_run_is_busy():
    entered, release = Event(), Event()
    backends = [FakeBackend(block=(entered, release)), FakeBackend()]
    index = 0

    def factory(config):
        nonlocal index
        backend = backends[index]
        index += 1
        return backend

    runtime = make_runtime(registration(factory=factory))
    first = runtime.create_run(RunConfig(rng_seed=123456789))
    second = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(first.run_id)
    runtime.start_run(second.run_id)
    thread = Thread(target=lambda: runtime.advance_run(first.run_id, 3))
    thread.start()
    assert entered.wait(2)
    result = runtime.advance_run(second.run_id, 2)
    assert result.resulting_tick == 2
    release.set()
    thread.join(3)
    assert not thread.is_alive()
    assert runtime.inspect_run(first.run_id).tick == 3


def test_published_snapshot_stays_stable_after_later_run_mutations():
    runtime = make_runtime(registration())
    created = runtime.create_run(RunConfig(rng_seed=123456789))
    runtime.start_run(created.run_id)
    result = runtime.advance_run(created.run_id, 7)
    latest = runtime.inspect_run(created.run_id)
    assert created.state == "created"
    assert created.tick == 0
    assert latest.state == "running"
    assert latest.tick == 7
    assert result.resulting_tick == 7
    with pytest.raises((AttributeError, TypeError)):
        result.outcome = "completed"


def test_initialization_failure_retains_secondary_cleanup_failure():
    backend = FakeBackend(init_fail=True, close_fail=True)
    runtime = make_runtime(registration(factory=lambda config: backend))
    snap = runtime.create_run(RunConfig(rng_seed=123456789))
    assert snap.state == "failed"
    assert "initialization exploded" in snap.failure_summary
    assert "close exploded" in snap.failure_summary


def test_run_context_owns_independent_rng_streams_and_manifest_provenance():
    runtime = make_runtime(registration())
    first = runtime.create_run(RunConfig(rng_seed=41))
    second = runtime.create_run(RunConfig(rng_seed=41))

    first_context = runtime._record(first.run_id).context
    second_context = runtime._record(second.run_id).context
    first_word = first_context.rng.stream("resources", 7).next_uint64()
    second_word = second_context.rng.stream("resources", 7).next_uint64()

    assert first_word == second_word
    assert first_context.rng is not second_context.rng
    assert runtime.run_manifest(first.run_id).run_id == first.run_id
    assert runtime.run_manifest(first.run_id).rng_descriptor.root_seed == 41


def test_os_entropy_is_explicit_and_manifest_records_generated_seed_before_draw():
    runtime = make_runtime(registration())
    snapshot = runtime.create_run(RunConfig(rng_seed_source="os_entropy"))
    manifest = runtime.run_manifest(snapshot.run_id)

    assert manifest.rng_descriptor.seed_origin == "os_entropy"
    assert 0 <= manifest.rng_descriptor.root_seed < (1 << 128)
    assert (
        manifest.rng_descriptor.root_seed
        == runtime._record(snapshot.run_id).context.rng.descriptor.root_seed
    )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"rng_seed": -1},
        {"rng_seed": 1 << 128},
        {"rng_seed": True},
        {"rng_seed_source": "caller"},
        {"rng_seed": 1, "rng_seed_source": "os_entropy"},
        {"rng_seed_source": "implicit"},
    ],
)
def test_run_config_rejects_invalid_rng_seed_policies(kwargs):
    with pytest.raises(ValueError):
        RunConfig(**kwargs)


def test_run_manifest_fingerprint_includes_canonical_source_config_identity():
    fingerprint = "a" * 64
    runtime = make_runtime(registration())
    snapshot = runtime.create_run(
        RunConfig(rng_seed=1234, source_config_fingerprint=fingerprint)
    )

    manifest = runtime.run_manifest(snapshot.run_id)
    assert manifest.config_fingerprint
    assert manifest.config_fingerprint != fingerprint
    assert fingerprint in manifest.to_json()


class CounterCodec:
    component_id = "counter"
    schema_version = "counter-v1"

    def encode(self, state):
        return {"value": state["value"]}

    def decode(self, payload):
        return {"value": payload["value"]}


class CheckpointBackend(FakeBackend):
    def export_state(self):
        return {
            "schema_version": "fake-state-v1",
            "tick": self.tick,
        }

    def import_state(self, state):
        self.tick = state["tick"]


def checkpoint_registration(backend):
    return SchedulerRegistration(
        scheduler_id="checkpoint",
        factory=lambda config: backend,
        description="checkpoint test backend",
        supports_state_export=True,
        supports_state_import=True,
    )


def test_runtime_captures_explicit_model_scheduler_and_rng_state():
    backend = CheckpointBackend()
    runtime = make_runtime(checkpoint_registration(backend))
    created = runtime.create_run(RunConfig(scheduler_id="checkpoint", rng_seed=987))
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 5)
    run_context = runtime._record(created.run_id).context
    run_context.rng.stream("resources", 2).next_uint64()

    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 41}},
    )

    assert checkpoint.run_id == created.run_id
    assert checkpoint.scheduler_id == "checkpoint"
    assert checkpoint.tick == 5
    assert checkpoint.model_state["counter"]["payload"] == {"value": 41}
    assert checkpoint.scheduler_state == {
        "schema_version": "fake-state-v1",
        "tick": 5,
    }
    assert '"root_seed":"987"' in checkpoint.run_manifest
    assert '"streams":[' in checkpoint.rng_snapshot


def test_runtime_refuses_checkpoint_when_scheduler_does_not_advertise_export():
    backend = FakeBackend()
    runtime = make_runtime(registration(factory=lambda config: backend))
    created = runtime.create_run(RunConfig(rng_seed=987))
    runtime.start_run(created.run_id)

    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.checkpoint_run(
            created.run_id,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_components={"counter": {"value": 41}},
        )

    assert err.value.code == RuntimeErrorCode.ADAPTER_CONTRACT


def test_runtime_refuses_checkpoint_when_model_codec_set_is_incomplete():
    backend = CheckpointBackend()
    runtime = make_runtime(checkpoint_registration(backend))
    created = runtime.create_run(RunConfig(scheduler_id="checkpoint", rng_seed=987))
    runtime.start_run(created.run_id)

    with pytest.raises(RuntimeLifecycleError) as err:
        runtime.checkpoint_run(
            created.run_id,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_components={},
        )

    assert err.value.code == RuntimeErrorCode.ADAPTER_CONTRACT


def test_restore_refuses_scheduler_without_declared_import_support():
    backend = CheckpointBackend()
    runtime = make_runtime(checkpoint_registration(backend))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    created = runtime.create_run(config)
    runtime.start_run(created.run_id)
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )

    restore_backend = CheckpointBackend()
    restore_runtime = make_runtime(
        SchedulerRegistration(
            scheduler_id="checkpoint",
            factory=lambda config: restore_backend,
            description="checkpoint backend without import declaration",
            supports_state_export=True,
            supports_state_import=False,
        )
    )
    with pytest.raises(RuntimeLifecycleError) as err:
        restore_runtime.restore_checkpoint(
            checkpoint,
            config=config,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_state_factory=lambda decoded: decoded["counter"],
        )

    assert err.value.code == RuntimeErrorCode.ADAPTER_CONTRACT
    assert "does not support state import" in str(err.value)


def test_restore_rejects_duplicate_run_manifest_keys():
    backend = CheckpointBackend()
    runtime = make_runtime(checkpoint_registration(backend))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    created = runtime.create_run(config)
    runtime.start_run(created.run_id)
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )
    duplicate_manifest = checkpoint.run_manifest.replace(
        '"schema_version":', '"schema_version":"shadow", "schema_version":', 1
    )
    tampered = replace(checkpoint, run_manifest=duplicate_manifest)

    fresh_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    with pytest.raises(RuntimeLifecycleError, match="duplicate run manifest key"):
        fresh_runtime.restore_checkpoint(
            tampered,
            config=config,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_state_factory=lambda decoded: decoded["counter"],
        )


def test_restore_rejects_scheduler_missing_from_registry():
    backend = CheckpointBackend()
    runtime = make_runtime(checkpoint_registration(backend))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    created = runtime.create_run(config)
    runtime.start_run(created.run_id)
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )

    fresh_runtime = SchedulerRuntime(SchedulerRegistry())
    with pytest.raises(RuntimeLifecycleError) as err:
        fresh_runtime.restore_checkpoint(
            checkpoint,
            config=config,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_state_factory=lambda decoded: decoded["counter"],
        )

    assert err.value.code == RuntimeErrorCode.ADAPTER_CONTRACT
    assert "not registered for restore" in str(err.value)


def test_os_entropy_checkpoint_restores_generated_seed_and_stream_position():
    backend = CheckpointBackend()
    runtime = make_runtime(checkpoint_registration(backend))
    config = RunConfig(
        scheduler_id="checkpoint",
        rng_seed_source="os_entropy",
    )
    created = runtime.create_run(config)
    runtime.start_run(created.run_id)
    rng = runtime._record(created.run_id).context.rng
    stream = rng.stream("resources", 5)
    stream.next_uint64()
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 23}},
    )
    expected = stream.next_uint64()

    restored_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    restored = restored_runtime.restore_checkpoint(
        checkpoint,
        config=config,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_factory=lambda decoded: decoded["counter"],
    )

    restored_rng = restored_runtime._record(restored.run_id).context.rng
    assert restored_rng.descriptor.seed_origin == "os_entropy"
    assert restored_rng.stream("resources", 5).next_uint64() == expected


def test_restore_import_failure_closes_partial_backend_and_does_not_publish_run():
    class ImportFailureBackend(CheckpointBackend):
        def __init__(self):
            super().__init__()
            self.import_attempted = False

        def import_state(self, state):
            self.import_attempted = True
            raise ValueError("scheduler state rejected")

    source_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    created = source_runtime.create_run(config)
    source_runtime.start_run(created.run_id)
    checkpoint = source_runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )

    restore_backend = ImportFailureBackend()
    restore_runtime = make_runtime(checkpoint_registration(restore_backend))
    with pytest.raises(RuntimeLifecycleError, match="scheduler state rejected"):
        restore_runtime.restore_checkpoint(
            checkpoint,
            config=config,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_state_factory=lambda decoded: decoded["counter"],
        )

    assert restore_backend.import_attempted is True
    assert restore_backend.closed is True
    with pytest.raises(RuntimeLifecycleError) as error:
        restore_runtime.inspect_run(checkpoint.run_id)
    assert error.value.code == RuntimeErrorCode.UNKNOWN_RUN


def test_restore_duplicate_run_id_closes_new_backend_without_replacing_existing_run():
    source_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    created = source_runtime.create_run(config)
    source_runtime.start_run(created.run_id)
    checkpoint = source_runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )

    restore_backend = CheckpointBackend()
    restore_runtime = make_runtime(checkpoint_registration(restore_backend))
    existing = restore_runtime.create_run(config)
    assert existing.run_id != checkpoint.run_id
    # Seed the target runtime's identity map with an existing record.
    original_record = restore_runtime._record(existing.run_id)
    restore_runtime._runs[checkpoint.run_id] = original_record

    with pytest.raises(RuntimeLifecycleError, match="already exists"):
        restore_runtime.restore_checkpoint(
            checkpoint,
            config=config,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_state_factory=lambda decoded: decoded["counter"],
        )

    assert restore_backend.closed is True
    assert restore_runtime._record(checkpoint.run_id) is original_record


def test_restore_tick_mismatch_closes_backend_and_does_not_publish_run():
    class TickMismatchBackend(CheckpointBackend):
        def import_state(self, state):
            self.tick = state["tick"] + 1

    source_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    created = source_runtime.create_run(config)
    source_runtime.start_run(created.run_id)
    source_runtime.advance_run(created.run_id, 4)
    checkpoint = source_runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )

    restore_backend = TickMismatchBackend()
    restore_runtime = make_runtime(checkpoint_registration(restore_backend))
    with pytest.raises(RuntimeLifecycleError, match="tick/state validation failed"):
        restore_runtime.restore_checkpoint(
            checkpoint,
            config=config,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_state_factory=lambda decoded: decoded["counter"],
        )

    assert restore_backend.closed is True
    with pytest.raises(RuntimeLifecycleError) as error:
        restore_runtime.inspect_run(checkpoint.run_id)
    assert error.value.code == RuntimeErrorCode.UNKNOWN_RUN


def test_restore_rejects_backend_that_reports_failed_after_state_import():
    class FailedAfterImportBackend(CheckpointBackend):
        @property
        def failed(self):
            return True

    source_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    created = source_runtime.create_run(config)
    source_runtime.start_run(created.run_id)
    checkpoint = source_runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )

    restore_backend = FailedAfterImportBackend()
    restore_runtime = make_runtime(checkpoint_registration(restore_backend))
    with pytest.raises(RuntimeLifecycleError, match="tick/state validation failed"):
        restore_runtime.restore_checkpoint(
            checkpoint,
            config=config,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_state_factory=lambda decoded: decoded["counter"],
        )

    assert restore_backend.closed is True
    with pytest.raises(RuntimeLifecycleError) as error:
        restore_runtime.inspect_run(checkpoint.run_id)
    assert error.value.code == RuntimeErrorCode.UNKNOWN_RUN


def test_restore_rejects_backend_missing_import_method_even_when_declared_supported():
    class MissingImportBackend:
        def __init__(self):
            self.tick = 0
            self.closed = False
            self.initialized = False

        def initialize(self, context):
            self.initialized = True

        def advance_to(self, horizon):
            self.tick = horizon
            return horizon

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

    source_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    created = source_runtime.create_run(config)
    source_runtime.start_run(created.run_id)
    checkpoint = source_runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )

    restore_backend = MissingImportBackend()
    restore_runtime = make_runtime(checkpoint_registration(restore_backend))
    with pytest.raises(RuntimeLifecycleError, match="has no import_state"):
        restore_runtime.restore_checkpoint(
            checkpoint,
            config=config,
            state_codecs=StateCodecRegistry([CounterCodec()]),
            model_state_factory=lambda decoded: decoded["counter"],
        )

    assert restore_backend.initialized is False
    assert restore_backend.closed is True
    with pytest.raises(RuntimeLifecycleError) as error:
        restore_runtime.inspect_run(checkpoint.run_id)
    assert error.value.code == RuntimeErrorCode.UNKNOWN_RUN


def test_checkpoint_embeds_and_restores_complete_run_history_automatically():
    config = RunConfig(scheduler_id="checkpoint", rng_seed=987)
    source_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    created = source_runtime.create_run(config)
    source_runtime.record_model_event(created.run_id, "population-change", {"delta": 3})
    source_runtime.start_run(created.run_id)
    source_runtime.advance_run(created.run_id, 5)
    checkpoint = source_runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 12}},
    )
    history = RunHistory.from_json(source_runtime.run_history_json(created.run_id))
    assert checkpoint.schema_version == "sds-checkpoint-v2"
    assert checkpoint.run_history_json == history.to_json()

    restore_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    restored = restore_runtime.restore_checkpoint(
        checkpoint,
        config=config,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_factory=lambda decoded: decoded["counter"],
    )
    assert restored.run_id == created.run_id
    assert restore_runtime.run_history_json(created.run_id) == history.to_json()

    restore_runtime.resume_run(created.run_id)
    restore_runtime.advance_run(created.run_id, 6)
    restore_runtime.record_observation(
        created.run_id, "population", {"individuals": 15}
    )
    restore_runtime.stop_run(created.run_id)
    continued = RunHistory.from_json(restore_runtime.run_history_json(created.run_id))
    assert continued.run_id == created.run_id
    assert [record.kind for record in continued.records] == [
        "segment_started",
        "model_event",
        "observation",
        "segment_ended",
    ]
    assert continued.records[-2].tick == 6


def test_run_manifest_records_sorted_handler_versions_and_restores_them():
    config = RunConfig(
        scheduler_id="checkpoint",
        rng_seed=987,
        handler_versions_used={
            "storm_lifecycle": "3",
            "rainfall_pulse": "1",
        },
    )
    backend = CheckpointBackend()
    runtime = make_runtime(checkpoint_registration(backend))
    created = runtime.create_run(config)
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 2)
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 5}},
    )

    manifest_payload = json.loads(checkpoint.run_manifest)
    assert manifest_payload["schema_version"] == "sds-run-manifest-v3"
    assert manifest_payload["handler_versions_used"] == {
        "rainfall_pulse": "1",
        "storm_lifecycle": "3",
    }

    restored_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    restored_runtime.restore_checkpoint(
        checkpoint,
        config=config,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_factory=lambda components: components["counter"],
    )
    restored_manifest = restored_runtime.run_manifest(created.run_id)
    assert dict(restored_manifest.handler_versions_used) == {
        "rainfall_pulse": "1",
        "storm_lifecycle": "3",
    }


def test_run_config_detaches_and_sorts_handler_version_mapping():
    supplied = {"storm_lifecycle": "3", "rainfall_pulse": "1"}
    config = RunConfig(rng_seed=7, handler_versions_used=supplied)
    supplied["rainfall_pulse"] = "changed"

    assert dict(config.handler_versions_used) == {
        "rainfall_pulse": "1",
        "storm_lifecycle": "3",
    }
    with pytest.raises(TypeError):
        config.handler_versions_used["rainfall_pulse"] = "changed"


def test_legacy_v2_manifest_round_trips_without_new_provenance_field():
    backend = CheckpointBackend()
    runtime = make_runtime(checkpoint_registration(backend))
    config = RunConfig(scheduler_id="checkpoint", rng_seed=321)
    created = runtime.create_run(config)
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 8}},
    )

    legacy_payload = json.loads(checkpoint.run_manifest)
    legacy_payload["schema_version"] = "sds-run-manifest-v2"
    legacy_payload.pop("handler_versions_used")
    legacy_manifest = json.dumps(
        legacy_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    )
    legacy_checkpoint = replace(checkpoint, run_manifest=legacy_manifest)

    restored_runtime = make_runtime(checkpoint_registration(CheckpointBackend()))
    restored_runtime.restore_checkpoint(
        legacy_checkpoint,
        config=config,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_factory=lambda components: components["counter"],
    )
    restored_manifest = restored_runtime.run_manifest(created.run_id)
    assert restored_manifest.schema_version == "sds-run-manifest-v2"

    continued = restored_runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": {"value": 8}},
    )
    continued_payload = json.loads(continued.run_manifest)
    assert continued_payload["schema_version"] == "sds-run-manifest-v2"
    assert "handler_versions_used" not in continued_payload
