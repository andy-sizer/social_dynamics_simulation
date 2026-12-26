"""Contract tests for the MASON-style runtime scheduler adapter."""

from dataclasses import dataclass

import pytest

from event_scheduler import EventScheduler
from mason_event_scheduler_adapter import (
    MasonEventSchedulerBackend,
    build_mason_event_registration,
    build_mason_scheduler_registry,
)
from scheduler_runtime import (
    RunConfig,
    RuntimeErrorCode,
    RuntimeLifecycleError,
    SchedulerRegistry,
    SchedulerRuntime,
)


@dataclass
class CounterState:
    values: list[int | float]


class AppendEventCallback:
    checkpoint_callback_id = "append-event"
    checkpoint_state_schema_version = "append-event-v1"

    def __init__(self, state, label):
        self.state = state
        self.label = label

    def __call__(self, handle, time):
        self.state["events"].append((self.label, time))

    def export_checkpoint_state(self):
        return {"label": self.label}


class EventModelCodec:
    model_id = "mason-checkpoint-model"
    model_version = "1"
    state_schema_version = "mason-checkpoint-model-v1"

    def encode_state(self, state):
        return {"events": [list(item) for item in state["events"]]}

    def decode_state(self, payload):
        return {"events": [tuple(item) for item in payload["events"]]}


def checkpoint_event_provider(run_context, scheduler):
    state = run_context.simulation_state
    scheduler.schedule_at(2, AppendEventCallback(state, "once"))
    scheduler.schedule_every(3, AppendEventCallback(state, "repeat"), start_time=3)


def checkpoint_callback_resolver(run_context, callback_id, schema_version, state):
    if callback_id != "append-event" or schema_version != "append-event-v1":
        raise ValueError("unknown event callback codec")
    return AppendEventCallback(run_context.simulation_state, state["label"])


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



def test_mason_checkpoint_restore_matches_uninterrupted_event_trace():
    provider_calls = []

    def tracked_provider(context, scheduler):
        provider_calls.append(context.simulation_state)
        checkpoint_event_provider(context, scheduler)

    original_registration = build_mason_event_registration(
        tracked_provider, checkpoint_callback_resolver
    )
    original_registry = SchedulerRegistry(default_scheduler_id="mason_event")
    original_registry.register(original_registration, make_default=True)
    original_runtime = SchedulerRuntime(original_registry)
    initial_state = {"events": []}
    created = original_runtime.create_run(
        RunConfig(rng_seed=2468), initial_state=initial_state
    )
    original_runtime.start_run(created.run_id)
    original_runtime.advance_run(created.run_id, 2)
    checkpoint = original_runtime.create_checkpoint(created.run_id, EventModelCodec())

    original_runtime.advance_run(created.run_id, 6)
    original_runtime.advance_run(created.run_id, 7)
    expected_events = list(initial_state["events"])

    restored_registry = SchedulerRegistry(default_scheduler_id="mason_event")
    restored_registry.register(
        build_mason_event_registration(tracked_provider, checkpoint_callback_resolver),
        make_default=True,
    )
    restored_runtime = SchedulerRuntime(restored_registry)
    restored = restored_runtime.restore_checkpoint(checkpoint, EventModelCodec())

    assert restored.state == "paused"
    assert restored.tick == 2
    assert len(provider_calls) == 1
    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 6)
    restored_runtime.advance_run(restored.run_id, 7)

    restored_events = restored_runtime._record(
        restored.run_id
    ).context.simulation_state["events"]
    assert (
        restored_events
        == expected_events
        == [
            ("once", 2),
            ("repeat", 3),
            ("repeat", 6),
        ]
    )


def test_mason_checkpoint_registration_requires_explicit_callback_resolver():
    registration = build_mason_event_registration(
        checkpoint_event_provider, checkpoint_callback_resolver
    )

    assert registration.supports_state_export is True
    assert registration.supports_state_import is True



def test_mason_checkpoint_fails_closed_for_opaque_callback_even_with_resolver():
    registration = build_mason_event_registration(
        lambda context, scheduler: scheduler.schedule_at(
            10, lambda handle, time: None
        ),
        checkpoint_callback_resolver,
    )
    registry = SchedulerRegistry(default_scheduler_id="mason_event")
    registry.register(registration, make_default=True)
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(
        RunConfig(rng_seed=19), initial_state={"events": []}
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)

    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.create_checkpoint(created.run_id, EventModelCodec())
    assert error.value.code == RuntimeErrorCode.CHECKPOINT_UNSUPPORTED


def test_registry_builder_can_register_mason_as_default():
    registry = build_mason_scheduler_registry(
        provider, default_scheduler_id="mason_event"
    )

    assert registry.default_scheduler_id == "mason_event"
    assert registry.available_schedulers()[0].is_default is True


def test_registry_builder_rejects_blank_default_id():
    with pytest.raises(ValueError, match="non-empty string"):
        build_mason_scheduler_registry(provider, default_scheduler_id=" ")
