"""Contract tests for the MASON-style runtime scheduler adapter."""

from dataclasses import dataclass

import pytest

from event_scheduler import EventScheduler
from mason_event_scheduler_adapter import (
    MasonEventSchedulerBackend,
    build_mason_event_registration,
    build_mason_scheduler_registry,
)
from scheduler_runtime import RunConfig, SchedulerRegistry, SchedulerRuntime


@dataclass
class CounterState:
    values: list[int | float]


def provider(run_context, scheduler: EventScheduler) -> None:
    state = getattr(run_context, "simulation_state", run_context)
    scheduler.schedule_at(1, lambda handle, time: state.values.append(time))
    scheduler.schedule_at(3, lambda handle, time: state.values.append(time))


def test_adapter_advances_to_absolute_exclusive_horizon():
    state = CounterState([])
    backend = MasonEventSchedulerBackend(provider)
    backend.initialize(state)
    assert backend.completion_status == "active"

    assert backend.advance_to(1) == 0
    assert state.values == []
    assert backend.advance_to(3) == 1
    assert state.values == [1]
    assert backend.advance_to(4) == 1

    assert state.values == [1, 3]
    assert backend.current_time == 4


def test_adapter_rejects_advance_before_initialization():
    backend = MasonEventSchedulerBackend(provider)

    with pytest.raises(RuntimeError, match="initialized"):
        backend.advance_to(1)


def test_adapter_can_only_be_initialized_once():
    backend = MasonEventSchedulerBackend(provider)
    backend.initialize(CounterState([]))

    with pytest.raises(RuntimeError, match="already initialized"):
        backend.initialize(CounterState([]))


def test_event_provider_receives_authoritative_state_and_fresh_scheduler():
    seen = []
    state = CounterState([])

    def event_provider(model_state, scheduler):
        seen.append((model_state, scheduler))
        scheduler.schedule_at(2, lambda handle, time: model_state.values.append(time))

    backend = MasonEventSchedulerBackend(event_provider)
    backend.initialize(state)
    backend.advance_to(2)
    assert state.values == []
    backend.advance_to(3)

    assert seen[0][0] is state
    assert isinstance(seen[0][1], EventScheduler)
    assert state.values == [2]


def test_native_priority_order_is_preserved_by_adapter():
    state = CounterState([])

    def event_provider(model_state, scheduler):
        scheduler.schedule_at(
            1, lambda handle, time: model_state.values.append(2), priority=2
        )
        scheduler.schedule_at(
            1, lambda handle, time: model_state.values.append(1), priority=1
        )

    backend = MasonEventSchedulerBackend(event_provider)
    backend.initialize(state)
    backend.advance_to(1)
    assert state.values == []
    backend.advance_to(2)

    assert state.values == [1, 2]


def test_recurring_event_cancellation_remains_available_to_provider():
    state = CounterState([])

    def event_provider(model_state, scheduler):
        handle = scheduler.schedule_every(
            1, lambda event_handle, time: model_state.values.append(time)
        )
        scheduler.schedule_at(2, lambda event_handle, time: scheduler.cancel(handle))

    backend = MasonEventSchedulerBackend(event_provider)
    backend.initialize(state)
    backend.advance_to(4)

    assert state.values == [1]


def test_registration_builds_backend_for_runtime_registry():
    state = CounterState([])
    registry = SchedulerRegistry()
    registry.register(build_mason_event_registration(provider), make_default=True)
    runtime = SchedulerRuntime(registry)

    run = runtime.create_run(RunConfig(rng_seed=1234), initial_state=state)
    runtime.start_run(run.run_id)
    runtime.advance_run(run.run_id, 4)

    assert run.scheduler_id == "mason_event"
    assert state.values == [1, 3]
    assert registry.available_schedulers()[0].is_default is True


def test_explicit_selection_works_when_another_scheduler_is_default():
    state = CounterState([])
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(build_mason_event_registration(provider))
    runtime = SchedulerRuntime(registry)

    run = runtime.create_run(
        RunConfig(scheduler_id="mason_event", rng_seed=1234), initial_state=state
    )
    runtime.start_run(run.run_id)
    runtime.advance_run(run.run_id, 4)

    assert run.scheduler_id == "mason_event"
    assert state.values == [1, 3]


def test_each_run_gets_an_independent_native_event_scheduler():
    states = [CounterState([]), CounterState([])]
    registry = SchedulerRegistry()
    registry.register(build_mason_event_registration(provider), make_default=True)
    runtime = SchedulerRuntime(registry)

    first = runtime.create_run(RunConfig(rng_seed=1234), initial_state=states[0])
    second = runtime.create_run(RunConfig(rng_seed=1234), initial_state=states[1])
    runtime.start_run(first.run_id)
    runtime.start_run(second.run_id)
    runtime.advance_run(first.run_id, 2)
    runtime.advance_run(second.run_id, 4)

    assert first.run_id != second.run_id
    assert states[0].values == [1]
    assert states[1].values == [1, 3]


def test_factory_rejects_unexpected_scheduler_id():
    registration = build_mason_event_registration(provider)

    with pytest.raises(ValueError, match="unexpected scheduler id"):
        registration.factory(RunConfig(scheduler_id="other", rng_seed=1234))


def test_registration_does_not_claim_state_transfer_support():
    registration = build_mason_event_registration(provider)

    assert registration.supports_state_export is False
    assert registration.supports_state_import is False


def test_registry_builder_can_register_mason_as_default():
    registry = build_mason_scheduler_registry(
        provider, default_scheduler_id="mason_event"
    )

    assert registry.default_scheduler_id == "mason_event"
    assert registry.available_schedulers()[0].is_default is True


def test_registry_builder_rejects_blank_default_id():
    with pytest.raises(ValueError, match="non-empty string"):
        build_mason_scheduler_registry(provider, default_scheduler_id=" ")
