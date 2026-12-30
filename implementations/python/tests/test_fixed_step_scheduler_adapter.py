"""Contract tests for the fixed-step runtime adapter."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.core.persistence.checkpointing import StateCodecRegistry
from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
    FixedStepSchedulerBackend,
    build_default_scheduler_registry,
    build_fixed_step_registration,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)


@dataclass
class CounterState:
    count: int = 0


class IncrementProcess:
    name = "increment"
    stage = 0
    state_schema_version = "increment-process-v1"

    def __init__(self, state: CounterState) -> None:
        self.state = state

    def step(self, context) -> None:
        self.state.count += 1

    def export_state(self):
        return {}

    def import_state(self, state):
        if state != {}:
            raise ValueError("increment process state must be empty")


def provider(run_context):
    state = getattr(run_context, "simulation_state", run_context)
    return [IncrementProcess(state)]


def test_adapter_advances_to_absolute_tick_horizon():
    state = CounterState()
    backend = FixedStepSchedulerBackend(provider)
    backend.initialize(state)
    assert backend.completion_status == "active"

    assert backend.advance_to(2) == 2
    assert backend.advance_to(5) == 3

    assert state.count == 5
    assert backend.current_time == 5


def test_adapter_rejects_advance_before_initialization():
    backend = FixedStepSchedulerBackend(provider)

    with pytest.raises(RuntimeError, match="initialized"):
        backend.advance_to(1)


@pytest.mark.parametrize("horizon", [True, 1.5, "2", None])
def test_adapter_requires_integer_horizon(horizon):
    backend = FixedStepSchedulerBackend(provider)
    backend.initialize(CounterState())

    with pytest.raises(ValueError, match="integer tick"):
        backend.advance_to(horizon)


def test_adapter_rejects_backward_time():
    backend = FixedStepSchedulerBackend(provider)
    backend.initialize(CounterState())
    backend.advance_to(2)

    with pytest.raises(ValueError, match="backwards"):
        backend.advance_to(1)


def test_backend_can_only_be_initialized_once():
    backend = FixedStepSchedulerBackend(provider)
    backend.initialize(CounterState())

    with pytest.raises(RuntimeError, match="already initialized"):
        backend.initialize(CounterState())


def test_registration_builds_backend_for_runtime_registry():
    state = CounterState()
    registry = SchedulerRegistry()
    registry.register(build_fixed_step_registration(provider), make_default=True)
    runtime = SchedulerRuntime(registry)

    run = runtime.create_run(RunConfig(rng_seed=1234), initial_state=state)
    runtime.start_run(run.run_id)
    runtime.advance_run(run.run_id, 3)

    assert run.scheduler_id == "fixed_step"
    assert state.count == 3
    assert registry.available_schedulers()[0].is_default is True


def test_each_run_gets_fresh_backend_and_process_instances():
    states = [CounterState(), CounterState()]
    registry = SchedulerRegistry()
    registry.register(build_fixed_step_registration(provider), make_default=True)
    runtime = SchedulerRuntime(registry)

    first = runtime.create_run(RunConfig(rng_seed=1234), initial_state=states[0])
    second = runtime.create_run(RunConfig(rng_seed=1234), initial_state=states[1])
    runtime.start_run(first.run_id)
    runtime.start_run(second.run_id)
    runtime.advance_run(first.run_id, 2)
    runtime.advance_run(second.run_id, 4)

    assert first.run_id != second.run_id
    assert states[0].count == 2
    assert states[1].count == 4


def test_provider_receives_authoritative_state():
    seen = []
    state = CounterState()
    backend = FixedStepSchedulerBackend(lambda value: seen.append(value) or [])
    backend.initialize(state)

    assert seen == [state]


def test_factory_rejects_unexpected_scheduler_id():
    registration = build_fixed_step_registration(provider)

    with pytest.raises(ValueError, match="unexpected scheduler id"):
        registration.factory(RunConfig(scheduler_id="other", rng_seed=1234))


def test_registration_advertises_fixed_step_state_transfer_support():
    registration = build_fixed_step_registration(provider)

    assert registration.supports_state_export is True
    assert registration.supports_state_import is True


def test_scheduler_state_roundtrip_continues_at_exact_tick_with_rebuilt_processes():
    state = CounterState()
    first = FixedStepSchedulerBackend(provider)
    first.initialize(state)
    first.advance_to(4)
    saved = first.export_state()

    restored = FixedStepSchedulerBackend(provider)
    restored.initialize(state)
    restored.import_state(saved)
    assert restored.current_time == 4
    restored.advance_to(7)

    assert state.count == 7
    assert restored.current_time == 7


def test_scheduler_state_import_rejects_different_process_registration():
    state = CounterState()
    first = FixedStepSchedulerBackend(provider)
    first.initialize(state)
    first.advance_to(2)
    saved = first.export_state()

    different = FixedStepSchedulerBackend(lambda context: [])
    different.initialize(state)
    with pytest.raises(ValueError, match="process set"):
        different.import_state(saved)


def test_scheduler_state_export_rejects_failed_scheduler():
    class FailingProcess:
        name = "failure"
        stage = 0
        state_schema_version = "failing-process-v1"

        def step(self, context):
            raise RuntimeError("expected failure")

        def export_state(self):
            return {}

        def import_state(self, state):
            if state != {}:
                raise ValueError("failing process state must be empty")

    backend = FixedStepSchedulerBackend(lambda context: [FailingProcess()])
    backend.initialize(CounterState())
    with pytest.raises(RuntimeError, match="expected failure"):
        backend.advance_to(1)
    with pytest.raises(RuntimeError, match="failed scheduler"):
        backend.export_state()


def test_default_registry_registers_fixed_step_as_default():
    registry = build_default_scheduler_registry(provider)

    assert registry.default_scheduler_id == "fixed_step"
    assert registry.available_schedulers()[0].is_default is True


class CounterStateCodec:
    component_id = "counter"
    schema_version = "counter-v1"

    def encode(self, state):
        return {"count": state.count}

    def decode(self, payload):
        return {"count": payload["count"]}


def test_runtime_checkpoint_restore_matches_uninterrupted_fixed_step_run():
    config = RunConfig(scheduler_id="fixed_step", rng_seed=24680)
    codecs = StateCodecRegistry([CounterStateCodec()])

    original_state = CounterState()
    original_registry = SchedulerRegistry()
    original_registry.register(
        build_fixed_step_registration(provider), make_default=True
    )
    original_runtime = SchedulerRuntime(original_registry)
    original = original_runtime.create_run(config, initial_state=original_state)
    original_runtime.start_run(original.run_id)
    original_runtime.advance_run(original.run_id, 4)
    original_rng = original_runtime._record(original.run_id).context.rng
    original_stream = original_rng.stream("resources", 3)
    original_stream.next_uint64()

    checkpoint = original_runtime.checkpoint_run(
        original.run_id,
        state_codecs=codecs,
        model_components={"counter": original_state},
    )
    expected_next_random = original_stream.next_uint64()

    uninterrupted_state = CounterState()
    uninterrupted_registry = SchedulerRegistry()
    uninterrupted_registry.register(
        build_fixed_step_registration(provider), make_default=True
    )
    uninterrupted_runtime = SchedulerRuntime(uninterrupted_registry)
    uninterrupted = uninterrupted_runtime.create_run(
        config, initial_state=uninterrupted_state
    )
    uninterrupted_runtime.start_run(uninterrupted.run_id)
    uninterrupted_runtime.advance_run(uninterrupted.run_id, 7)

    restored_registry = SchedulerRegistry()
    restored_registry.register(
        build_fixed_step_registration(provider), make_default=True
    )
    restored_runtime = SchedulerRuntime(restored_registry)
    restored = restored_runtime.restore_checkpoint(
        checkpoint,
        config=config,
        state_codecs=codecs,
        model_state_factory=lambda decoded: CounterState(
            count=decoded["counter"]["count"]
        ),
    )

    assert restored.state == "paused"
    assert restored.tick == 4
    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 7)

    restored_context = restored_runtime._record(restored.run_id).context
    actual_next_random = restored_context.rng.stream("resources", 3).next_uint64()
    restored_state = restored_context.simulation_state

    assert restored_state.count == uninterrupted_state.count == 7
    assert actual_next_random == expected_next_random


def test_runtime_restore_rejects_configuration_fingerprint_mismatch():
    config = RunConfig(scheduler_id="fixed_step", rng_seed=24680)
    state = CounterState()
    registry = SchedulerRegistry()
    registry.register(build_fixed_step_registration(provider), make_default=True)
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(config, initial_state=state)
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 2)
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterStateCodec()]),
        model_components={"counter": state},
    )

    fresh_registry = SchedulerRegistry()
    fresh_registry.register(build_fixed_step_registration(provider), make_default=True)
    fresh_runtime = SchedulerRuntime(fresh_registry)
    with pytest.raises(Exception, match="fingerprint"):
        fresh_runtime.restore_checkpoint(
            checkpoint,
            config=RunConfig(scheduler_id="fixed_step", rng_seed=24681),
            state_codecs=StateCodecRegistry([CounterStateCodec()]),
            model_state_factory=lambda decoded: CounterState(
                count=decoded["counter"]["count"]
            ),
        )
