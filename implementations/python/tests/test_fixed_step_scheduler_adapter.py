"""Contract tests for the fixed-step runtime adapter."""

from copy import deepcopy
from dataclasses import dataclass

import pytest

from fixed_step_scheduler_adapter import (
    FixedStepSchedulerBackend,
    build_default_scheduler_registry,
    build_fixed_step_registration,
)
from scheduler_runtime import (\n    RunConfig,\n    RuntimeErrorCode,\n    RuntimeLifecycleError,\n    SchedulerRegistry,\n    SchedulerRuntime,\n)


@dataclass
class CounterState:
    count: int = 0


class IncrementProcess:
    name = "increment"
    stage = 0
    checkpoint_process_id = "counter-increment"
    checkpoint_state_schema_version = "counter-increment-v1"

    def __init__(self, state: CounterState) -> None:
        self.state = state

    def step(self, context) -> None:
        self.state.count += 1

    def export_checkpoint_state(self):
        return {}

    def restore_checkpoint_state(self, payload):
        if payload != {}:
            raise ValueError("increment process has no process-local state")


class CounterStateCodec:
    model_id = "fixed-step-counter"
    model_version = "1"
    state_schema_version = "fixed-step-counter-v1"

    def encode_state(self, state):
        return {"count": state.count}

    def decode_state(self, payload):
        return CounterState(**deepcopy(payload))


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


def test_registration_advertises_backend_checkpoint_protocol_support():
    registration = build_fixed_step_registration(provider)

    assert registration.supports_state_export is True
    assert registration.supports_state_import is True



def test_fixed_step_runtime_checkpoint_restore_matches_uninterrupted_execution():
    original_state = CounterState()
    original_registry = build_default_scheduler_registry(provider)
    original_runtime = SchedulerRuntime(original_registry)
    created = original_runtime.create_run(
        RunConfig(rng_seed=987654321), initial_state=original_state
    )
    original_runtime.start_run(created.run_id)
    original_runtime.advance_run(created.run_id, 2)
    checkpoint = original_runtime.create_checkpoint(
        created.run_id, CounterStateCodec()
    )

    original_runtime.advance_run(created.run_id, 5)
    uninterrupted_count = original_state.count

    restored_state_holder = []

    def restored_provider(context):
        restored_state_holder.append(context.simulation_state)
        return provider(context)

    restored_registry = build_default_scheduler_registry(restored_provider)
    restored_runtime = SchedulerRuntime(restored_registry)
    restored = restored_runtime.restore_checkpoint(checkpoint, CounterStateCodec())

    assert restored.state == "paused"
    assert restored.tick == 2
    assert restored_state_holder[0].count == 2
    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 5)

    assert restored_state_holder[0].count == uninterrupted_count == 5
    assert restored_runtime.inspect_run(restored.run_id).tick == 5



def test_fixed_step_checkpoint_is_disabled_for_process_without_state_codec():
    class OrdinaryProcess:
        name = "ordinary"
        stage = 0

        def step(self, context):
            return None

    state = CounterState()
    registry = build_default_scheduler_registry(
        lambda context: [OrdinaryProcess()]
    )
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(RunConfig(rng_seed=12), initial_state=state)
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)

    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.create_checkpoint(created.run_id, CounterStateCodec())
    assert error.value.code == RuntimeErrorCode.CHECKPOINT_UNSUPPORTED


def test_default_registry_registers_fixed_step_as_default():
    registry = build_default_scheduler_registry(provider)

    assert registry.default_scheduler_id == "fixed_step"
    assert registry.available_schedulers()[0].is_default is True
