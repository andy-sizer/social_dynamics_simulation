"""Contract tests for the Mesa-style hybrid scheduler runtime adapter."""

from dataclasses import dataclass

import pytest

from hybrid_abm import HybridContext
from mesa_hybrid_scheduler_adapter import (
    MesaHybridSchedulerBackend,
    build_mesa_hybrid_registration,
    build_mesa_hybrid_scheduler_registry,
)
from scheduler_runtime import (
    RunConfig,
    RuntimeErrorCode,
    RuntimeLifecycleError,
    SchedulerRuntime,
)


class CheckpointableRecurringProcess:
    name = "checkpoint-recurring"
    stage = 1
    checkpoint_process_id = "mesa-recurring"
    checkpoint_state_schema_version = "mesa-recurring-v1"

    def __init__(self, state):
        self.state = state
        self.last_step = -1

    def step(self, context):
        self.state["count"] += 1
        self.last_step = context.step_index

    def export_checkpoint_state(self):
        return {"last_step": self.last_step}

    def restore_checkpoint_state(self, payload):
        self.last_step = payload["last_step"]


class CheckpointableMesaEvent:
    checkpoint_callback_id = "mesa-event"
    checkpoint_state_schema_version = "mesa-event-v1"

    def __init__(self, state, label):
        self.state = state
        self.label = label

    def __call__(self, handle, time):
        self.state["events"].append((self.label, time))

    def export_checkpoint_state(self):
        return {"label": self.label}


class MesaModelCodec:
    model_id = "mesa-checkpoint-model"
    model_version = "1"
    state_schema_version = "mesa-checkpoint-model-v1"

    def encode_state(self, state):
        return {
            "count": state["count"],
            "events": [list(item) for item in state["events"]],
        }

    def decode_state(self, payload):
        return {
            "count": payload["count"],
            "events": [tuple(item) for item in payload["events"]],
        }


def checkpoint_mesa_provider(run_context, scheduler):
    state = run_context.simulation_state
    scheduler.register(CheckpointableRecurringProcess(state))
    scheduler.schedule_at(2, CheckpointableMesaEvent(state, "one-off"))


def checkpoint_mesa_process_resolver(run_context, process_id, schema_version, state):
    if process_id != "mesa-recurring" or schema_version != "mesa-recurring-v1":
        raise ValueError("unknown Mesa process codec")
    return CheckpointableRecurringProcess(run_context.simulation_state)


def checkpoint_mesa_callback_resolver(run_context, callback_id, schema_version, state):
    if callback_id != "mesa-event" or schema_version != "mesa-event-v1":
        raise ValueError("unknown Mesa callback codec")
    return CheckpointableMesaEvent(run_context.simulation_state, state["label"])


@dataclass
class RecordingProcess:
    name: str
    stage: int
    calls: list[tuple[str, int | float, int]]

    def step(self, context: HybridContext) -> None:
        self.calls.append((self.name, context.time, context.step_index))


def provider(run_context, scheduler):
    state = getattr(run_context, "simulation_state", run_context)
    scheduler.register(RecordingProcess("later", 2, state["calls"]))
    scheduler.register(RecordingProcess("early", 1, state["calls"]))
    scheduler.schedule_at(
        1, lambda handle, time: state["calls"].append(("event", time, -1))
    )


def test_backend_initializes_provider_and_advances_with_exclusive_horizon():
    state = {"calls": []}
    backend = MesaHybridSchedulerBackend(provider)
    backend.initialize(state)
    assert backend.completion_status == "active"

    assert backend.advance_to(1) == 2
    assert state["calls"] == [("early", 0, 0), ("later", 0, 0)]
    assert backend.pending_event_count == 1
    assert backend.advance_to(2) == 3

    assert state["calls"] == [
        ("early", 0, 0),
        ("later", 0, 0),
        ("event", 1, -1),
        ("early", 1, 1),
        ("later", 1, 1),
    ]
    assert backend.current_time == 2
    assert backend.failed is False
    assert backend.pending_event_count == 0


def test_mesa_hybrid_checkpoint_restore_matches_uninterrupted_execution():
    provider_calls = []

    def tracked_provider(context, scheduler):
        provider_calls.append(context.simulation_state)
        checkpoint_mesa_provider(context, scheduler)

    def registration():
        return build_mesa_hybrid_registration(
            tracked_provider,
            process_resolver=checkpoint_mesa_process_resolver,
            callback_resolver=checkpoint_mesa_callback_resolver,
        )

    original_registry = build_mesa_hybrid_scheduler_registry(
        tracked_provider,
        process_resolver=checkpoint_mesa_process_resolver,
        callback_resolver=checkpoint_mesa_callback_resolver,
    )
    original_runtime = SchedulerRuntime(original_registry)
    initial_state = {"count": 0, "events": []}
    created = original_runtime.create_run(
        RunConfig(rng_seed=8765), initial_state=initial_state
    )
    original_runtime.start_run(created.run_id)
    original_runtime.advance_run(created.run_id, 3)
    checkpoint = original_runtime.create_checkpoint(created.run_id, MesaModelCodec())

    original_runtime.advance_run(created.run_id, 6)
    expected_state = {
        "count": initial_state["count"],
        "events": list(initial_state["events"]),
    }

    restored_registry = build_mesa_hybrid_scheduler_registry(
        tracked_provider,
        process_resolver=checkpoint_mesa_process_resolver,
        callback_resolver=checkpoint_mesa_callback_resolver,
    )
    restored_runtime = SchedulerRuntime(restored_registry)
    restored = restored_runtime.restore_checkpoint(checkpoint, MesaModelCodec())
    assert restored.tick == 3
    assert restored.state == "paused"
    assert len(provider_calls) == 1

    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 6)
    restored_state = restored_runtime._record(restored.run_id).context.simulation_state
    assert restored_state == expected_state
    assert restored_state == {"count": 6, "events": [("one-off", 2)]}


def test_mesa_registration_requires_both_explicit_resolvers():
    registration = build_mesa_hybrid_registration(
        checkpoint_mesa_provider,
        process_resolver=checkpoint_mesa_process_resolver,
        callback_resolver=checkpoint_mesa_callback_resolver,
    )
    assert registration.supports_state_export is True
    assert registration.supports_state_import is True


def test_mesa_checkpoint_fails_closed_when_registered_process_lacks_codec():
    registry = build_mesa_hybrid_scheduler_registry(
        provider,
        process_resolver=checkpoint_mesa_process_resolver,
        callback_resolver=checkpoint_mesa_callback_resolver,
    )
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(
        RunConfig(rng_seed=4), initial_state={"calls": [], "count": 0, "events": []}
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 2)

    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.create_checkpoint(created.run_id, MesaModelCodec())
    assert error.value.code == RuntimeErrorCode.CHECKPOINT_UNSUPPORTED


def test_backend_requires_initialization_before_advance_and_properties():
    backend = MesaHybridSchedulerBackend(lambda state, scheduler: None)
    with pytest.raises(RuntimeError, match="initialized before advancing"):
        backend.advance_to(1)
    with pytest.raises(RuntimeError, match="not been initialized"):
        _ = backend.current_time
    with pytest.raises(RuntimeError, match="not been initialized"):
        _ = backend.failed
    with pytest.raises(RuntimeError, match="not been initialized"):
        _ = backend.pending_event_count


def test_backend_cannot_be_initialized_twice():
    backend = MesaHybridSchedulerBackend(lambda state, scheduler: None)
    backend.initialize({})
    with pytest.raises(RuntimeError, match="already initialized"):
        backend.initialize({})


def test_non_callable_process_provider_is_rejected():
    with pytest.raises(TypeError, match="process_provider"):
        MesaHybridSchedulerBackend(None)


def test_registration_exposes_capabilities_without_state_transfer():
    registration = build_mesa_hybrid_registration(lambda state, scheduler: None)
    assert registration.scheduler_id == "mesa_hybrid_abm"
    assert "staged_process_order" in registration.capabilities
    assert "event_rescheduling" in registration.capabilities
    assert registration.supports_state_export is False
    assert registration.supports_state_import is False


def test_factory_uses_configured_step_size():
    state = {"calls": []}
    registry = build_mesa_hybrid_scheduler_registry(
        lambda run_context, scheduler: scheduler.register(
            RecordingProcess(
                "process",
                0,
                run_context.simulation_state["calls"],
            )
        )
    )
    runtime = SchedulerRuntime(registry)
    run = runtime.create_run(
        RunConfig(options={"step_size": 1}, rng_seed=1234), initial_state=state
    )
    runtime.start_run(run.run_id)
    runtime.advance_run(run.run_id, 2)

    assert state["calls"] == [("process", 0, 0), ("process", 1, 1)]
    assert runtime.inspect_run(run.run_id).tick == 2


def test_factory_rejects_unknown_backend_options():
    registration = build_mesa_hybrid_registration(lambda state, scheduler: None)
    with pytest.raises(ValueError, match="unsupported Mesa scheduler option"):
        registration.factory(
            RunConfig(
                scheduler_id="mesa_hybrid_abm", options={"unknown": True}, rng_seed=1234
            )
        )


def test_factory_rejects_wrong_scheduler_id():
    registration = build_mesa_hybrid_registration(lambda state, scheduler: None)
    with pytest.raises(ValueError, match="unexpected scheduler id"):
        registration.factory(RunConfig(scheduler_id="other", rng_seed=1234))


def test_registry_selection_creates_independent_backends_per_run():
    state_a = {"calls": []}
    state_b = {"calls": []}
    registry = build_mesa_hybrid_scheduler_registry(provider)
    runtime = SchedulerRuntime(registry)

    first = runtime.create_run(RunConfig(rng_seed=1234), initial_state=state_a)
    second = runtime.create_run(RunConfig(rng_seed=1234), initial_state=state_b)

    assert first.scheduler_id == "mesa_hybrid_abm"
    assert first.run_id != second.run_id
    runtime.start_run(first.run_id)
    runtime.advance_run(first.run_id, 1)
    assert len(state_a["calls"]) == 2
    assert state_b["calls"] == []


def test_provider_failure_does_not_mark_backend_initialized():
    def fail(state, scheduler):
        raise LookupError("provider failed")

    backend = MesaHybridSchedulerBackend(fail)
    with pytest.raises(LookupError, match="provider failed"):
        backend.initialize({})
    with pytest.raises(RuntimeError, match="initialized before advancing"):
        backend.advance_to(1)
