"""Contract tests for the Mesa-style hybrid scheduler runtime adapter."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.core.persistence.checkpointing import StateCodecRegistry
from social_dynamics_simulation.scheduling.adapters.mesa_hybrid_scheduler_adapter import (
    MesaHybridSchedulerBackend,
    build_mesa_hybrid_registration,
    build_mesa_hybrid_scheduler_registry,
)
from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.contracts import PortableEventRef
from social_dynamics_simulation.scheduling.engines.hybrid_abm import HybridContext
from social_dynamics_simulation.scheduling.engines.portable_hybrid_abm import (
    PortableHybridABM,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)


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


@dataclass
class PortableRecordingProcess:
    state: dict
    name: str = "counter"
    stage: int = 1
    state_schema_version: str = "counter-process-v1"
    local_count: int = 0

    def step(self, context: HybridContext) -> None:
        self.state["calls"].append(("process", context.time, context.step_index))
        self.local_count += 1

    def export_state(self):
        return {"local_count": self.local_count}

    def import_state(self, payload):
        self.local_count = payload["local_count"]


class MesaStateCodec:
    component_id = "mesa-state"
    schema_version = "mesa-state-v1"

    def encode(self, state):
        return {"calls": [list(item) for item in state["calls"]]}

    def decode(self, payload):
        return {"calls": [tuple(item) for item in payload["calls"]]}


def portable_mesa_registry_factory(run_context):
    state = run_context.simulation_state
    registry = CallbackRegistry()
    registry.register(
        "mesa.record_event",
        "mesa-event-v1",
        lambda payload: lambda handle, tick: state["calls"].append(("event", tick, -1)),
    )
    return registry


def portable_mesa_provider(run_context, scheduler):
    assert isinstance(scheduler, PortableHybridABM)
    scheduler.register(PortableRecordingProcess(run_context.simulation_state))
    scheduler.schedule_registered_at(3, "mesa.record_event", priority=2)


def portable_mesa_registration():
    return build_mesa_hybrid_registration(
        portable_mesa_provider,
        callback_registry_factory=portable_mesa_registry_factory,
    )


def test_portable_mesa_registration_advertises_checkpoint_support_conditionally():
    portable = portable_mesa_registration()
    legacy = build_mesa_hybrid_registration(provider)

    assert portable.supports_state_export is True
    assert portable.supports_state_import is True
    assert legacy.supports_state_export is False
    assert legacy.supports_state_import is False


def test_portable_mesa_backend_requires_registered_event_callbacks():
    state = {"calls": []}

    def invalid_provider(run_context, scheduler):
        scheduler.register(PortableRecordingProcess(run_context.simulation_state))
        scheduler.schedule_at(2, lambda handle, tick: None)

    backend = MesaHybridSchedulerBackend(
        invalid_provider, callback_registry_factory=portable_mesa_registry_factory
    )
    with pytest.raises(TypeError, match="schedule_registered_at"):
        backend.initialize(type("Context", (), {"simulation_state": state})())


@pytest.mark.parametrize("split_tick", [1, 2, 3])
def test_portable_mesa_runtime_checkpoint_restore_continues_processes_and_events(
    split_tick,
):
    config = RunConfig(
        scheduler_id="mesa_hybrid_abm",
        options={"step_size": 1},
        rng_seed=4455,
    )
    source_state = {"calls": []}
    source_registry = SchedulerRegistry(default_scheduler_id="mesa_hybrid_abm")
    source_registry.register(portable_mesa_registration())
    source_runtime = SchedulerRuntime(source_registry)
    source_run = source_runtime.create_run(config, initial_state=source_state)
    source_runtime.start_run(source_run.run_id)
    source_runtime.advance_run(source_run.run_id, split_tick)

    codecs = StateCodecRegistry([MesaStateCodec()])
    checkpoint = source_runtime.checkpoint_run(
        source_run.run_id,
        state_codecs=codecs,
        model_components={"mesa-state": source_state},
    )
    source_runtime.advance_run(source_run.run_id, 5)
    uninterrupted_trace = list(source_state["calls"])

    restored_registry = SchedulerRegistry(default_scheduler_id="mesa_hybrid_abm")
    restored_registry.register(portable_mesa_registration())
    restored_runtime = SchedulerRuntime(restored_registry)
    restored_states = []

    def restore_model(decoded):
        state = decoded["mesa-state"]
        restored_states.append(state)
        return state

    restored = restored_runtime.restore_checkpoint(
        checkpoint,
        config=config,
        state_codecs=codecs,
        model_state_factory=restore_model,
    )
    assert restored.state == "paused"
    assert restored.tick == split_tick

    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 5)

    assert restored_states[0] is not source_state
    assert restored_states[0]["calls"] == uninterrupted_trace
    assert restored_states[0]["calls"] == [
        ("process", 0, 0),
        ("process", 1, 1),
        ("process", 2, 2),
        ("process", 3, 3),
        ("event", 3, -1),
        ("process", 4, 4),
    ]


def test_portable_mesa_import_validates_all_callbacks_before_process_mutation():
    state = {"calls": []}
    process_instances = []

    def provider_with_reference(run_context, scheduler):
        process = PortableRecordingProcess(run_context.simulation_state)
        process_instances.append(process)
        scheduler.register(process)
        scheduler.schedule_registered_at(3, "mesa.record_event")

    backend = MesaHybridSchedulerBackend(
        provider_with_reference,
        callback_registry_factory=portable_mesa_registry_factory,
    )
    backend.initialize(type("Context", (), {"simulation_state": state})())
    exported = backend.export_state()
    tampered = dict(exported)
    tampered["processes"] = [dict(exported["processes"][0])]
    tampered["processes"][0]["state"] = {"local_count": 99}
    tampered["events"] = [dict(exported["events"][0])]
    tampered["events"][0]["callback"] = {
        "callback_id": "unknown.event",
        "schema_version": "v1",
        "payload": {},
    }

    with pytest.raises(ValueError, match="unknown callback"):
        backend.import_state(tampered)

    assert process_instances[0].local_count == 0


def test_portable_reference_cannot_address_native_registered_event():
    registry = CallbackRegistry()
    registry.register(
        "native",
        "native-v1",
        lambda _payload: lambda _handle, _tick: None,
    )
    scheduler = PortableHybridABM(step_size=1, callback_registry=registry)
    scheduler.bind_run_identity("mesa-run")
    native_handle = scheduler.schedule_registered_at(4, "native")
    forged = PortableEventRef("mesa-run", native_handle.event_id)

    with pytest.raises(ValueError, match="does not identify a portable event"):
        scheduler.cancel_portable(forged)
    with pytest.raises(ValueError, match="does not identify a portable event"):
        scheduler.reschedule_portable(forged, 8)
