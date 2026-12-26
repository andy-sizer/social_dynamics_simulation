"""Contract tests for the fixed-step runtime adapter."""

from dataclasses import dataclass

import pytest

from fixed_step_scheduler_adapter import (
    FixedStepSchedulerBackend,
    build_default_scheduler_registry,
    build_fixed_step_registration,
)
from scheduler_runtime import RunConfig, SchedulerRegistry, SchedulerRuntime


@dataclass
class CounterState:
    count: int = 0


class IncrementProcess:
    name = "increment"
    stage = 0

    def __init__(self, state: CounterState) -> None:
        self.state = state

    def step(self, context) -> None:
        self.state.count += 1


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
    with pytest.raises(ValueError, match="identity/order"):
        different.import_state(saved)


def test_scheduler_state_export_rejects_failed_scheduler():
    class FailingProcess:
        name = "failure"
        stage = 0

        def step(self, context):
            raise RuntimeError("expected failure")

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
