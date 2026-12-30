"""Tests for portable engine-level hybrid scheduler continuation state."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.core.persistence.checkpointing import StateCodecRegistry
from social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter import (
    EngineHybridSchedulerBackend,
    build_engine_hybrid_registration,
)
from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.contracts import PortableEventRef
from social_dynamics_simulation.scheduling.engines.engine_hybrid import AdvanceContext
from social_dynamics_simulation.scheduling.engines.portable_engine_hybrid import (
    PortableEngineHybrid,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)


@dataclass
class PortableTimeProcess:
    state: dict
    name: str = "continuous"
    state_schema_version: str = "engine-process-v1"
    advance_count: int = 0

    def advance(self, context: AdvanceContext) -> None:
        self.state["intervals"].append((context.start_time, context.end_time))
        self.advance_count += 1

    def export_state(self):
        return {"advance_count": self.advance_count}

    def import_state(self, payload):
        self.advance_count = payload["advance_count"]


class EngineStateCodec:
    component_id = "engine-state"
    schema_version = "engine-state-v1"

    def encode(self, state):
        return {
            "intervals": [list(interval) for interval in state["intervals"]],
            "events": list(state["events"]),
        }

    def decode(self, payload):
        return {
            "intervals": [tuple(interval) for interval in payload["intervals"]],
            "events": list(payload["events"]),
        }


def callback_registry_factory(run_context):
    state = run_context.simulation_state
    registry = CallbackRegistry()
    registry.register(
        "engine.record_event",
        "engine-event-v1",
        lambda payload: lambda event_ref, tick: state["events"].append(
            [tick, event_ref.run_id, event_ref.event_id]
        ),
    )
    return registry


def process_provider(run_context, engine):
    assert isinstance(engine, PortableEngineHybrid)
    engine.register(PortableTimeProcess(run_context.simulation_state))
    engine.schedule_portable_at(3, "engine.record_event", priority=2)


def portable_registration():
    return build_engine_hybrid_registration(
        process_provider, callback_registry_factory=callback_registry_factory
    )


@pytest.mark.parametrize("split_tick", [1, 2, 3, 4])
def test_runtime_checkpoint_restore_preserves_engine_continuation(split_tick):
    config = RunConfig(
        scheduler_id="engine_hybrid",
        options={"integration_step": 2},
        rng_seed=5544,
    )
    source_state = {"intervals": [], "events": []}
    source_registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    source_registry.register(portable_registration())
    source_runtime = SchedulerRuntime(source_registry)
    source_run = source_runtime.create_run(config, initial_state=source_state)
    source_runtime.start_run(source_run.run_id)
    source_runtime.advance_run(source_run.run_id, split_tick)

    codecs = StateCodecRegistry([EngineStateCodec()])
    checkpoint = source_runtime.checkpoint_run(
        source_run.run_id,
        state_codecs=codecs,
        model_components={"engine-state": source_state},
    )
    source_runtime.advance_run(source_run.run_id, 6)
    uninterrupted = {
        "intervals": list(source_state["intervals"]),
        "events": list(source_state["events"]),
    }

    restored_registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    restored_registry.register(portable_registration())
    restored_runtime = SchedulerRuntime(restored_registry)
    restored_states = []

    def restore_model(decoded):
        state = decoded["engine-state"]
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
    restored_runtime.advance_run(restored.run_id, 6)

    assert restored_states[0] is not source_state
    assert restored_states[0] == uninterrupted
    assert restored_states[0]["events"] == [[3, source_run.run_id, 1]]


def test_portable_registration_advertises_checkpoint_support_conditionally():
    portable = portable_registration()
    legacy = build_engine_hybrid_registration(lambda state, engine: None)

    assert portable.supports_state_export is True
    assert portable.supports_state_import is True
    assert legacy.supports_state_export is False
    assert legacy.supports_state_import is False


def test_portable_engine_resolves_callbacks_before_mutating_process_state():
    state = {"intervals": [], "events": []}
    processes = []

    def provider(run_context, engine):
        process = PortableTimeProcess(run_context.simulation_state)
        processes.append(process)
        engine.register(process)
        engine.schedule_portable_at(3, "engine.record_event")

    backend = EngineHybridSchedulerBackend(
        provider, callback_registry_factory=callback_registry_factory
    )
    backend.initialize(
        type(
            "Context",
            (),
            {"simulation_state": state, "run_id": "engine-test-run"},
        )()
    )
    exported = backend.export_state()
    tampered = dict(exported)
    tampered["processes"] = [dict(exported["processes"][0])]
    tampered["processes"][0]["state"] = {"advance_count": 88}
    tampered["events"] = [dict(exported["events"][0])]
    tampered["events"][0]["callback"] = {
        "callback_id": "unknown.engine.event",
        "schema_version": "v1",
        "payload": {},
    }

    with pytest.raises(ValueError, match="unknown callback"):
        backend.import_state(tampered)

    assert processes[0].advance_count == 0


def test_portable_engine_rejects_arbitrary_python_callbacks():
    state = {"intervals": [], "events": []}

    def invalid_provider(run_context, engine):
        engine.register(PortableTimeProcess(run_context.simulation_state))
        engine.schedule_at(2, lambda handle, tick: None)

    backend = EngineHybridSchedulerBackend(
        invalid_provider, callback_registry_factory=callback_registry_factory
    )
    with pytest.raises(TypeError, match="schedule_registered_at"):
        backend.initialize(type("Context", (), {"simulation_state": state})())


def test_portable_engine_requires_process_state_protocol():
    class IncompleteProcess:
        name = "incomplete"

        def advance(self, context):
            pass

    def invalid_provider(run_context, engine):
        engine.register(IncompleteProcess())

    backend = EngineHybridSchedulerBackend(
        invalid_provider, callback_registry_factory=callback_registry_factory
    )
    with pytest.raises(RuntimeError, match="portable process-state protocol"):
        backend.initialize(
            type(
                "Context",
                (),
                {"simulation_state": {"intervals": [], "events": []}},
            )()
        )


def test_portable_engine_event_reference_survives_state_restore_and_reschedule():
    observed = []
    registry = CallbackRegistry()
    registry.register(
        "record",
        "engine-record-v1",
        lambda _payload: lambda reference, time: observed.append((reference, time)),
    )
    source = PortableEngineHybrid(integration_step=1, callback_registry=registry)
    source.bind_run_identity("engine-portable-ref")
    reference = source.schedule_portable_at(8, "record")
    state = source.export_state()

    target_registry = CallbackRegistry()
    target_registry.register(
        "record",
        "engine-record-v1",
        lambda _payload: lambda event_ref, time: observed.append((event_ref, time)),
    )
    target = PortableEngineHybrid(integration_step=1, callback_registry=target_registry)
    target.bind_run_identity("engine-portable-ref")
    target.import_state(state)
    target.reschedule_portable(reference, 4)
    target.run_before(5)

    assert observed == [(reference, 4)]


def test_portable_engine_event_reference_rejects_wrong_run_identity():
    registry = CallbackRegistry()
    registry.register(
        "record", "engine-record-v1", lambda _payload: lambda *_args: None
    )
    engine = PortableEngineHybrid(integration_step=1, callback_registry=registry)
    engine.bind_run_identity("engine-run-a")
    reference = engine.schedule_portable_at(4, "record")

    with pytest.raises(ValueError, match="another run"):
        engine.cancel_portable(PortableEventRef("engine-run-b", reference.event_id))


def test_engine_hybrid_v1_state_remains_restorable_without_portable_refs():
    observed = []
    source_registry = CallbackRegistry()
    source_registry.register(
        "legacy",
        "legacy-v1",
        lambda _payload: lambda handle, time: observed.append((handle.event_id, time)),
    )
    source = PortableEngineHybrid(integration_step=1, callback_registry=source_registry)
    source.schedule_registered_at(3, "legacy")
    legacy_state = source.export_state()
    legacy_state["schema_version"] = "engine-hybrid-continuation-v1"
    legacy_state["events"][0].pop("event_ref_protocol_version")

    target_registry = CallbackRegistry()
    target_registry.register(
        "legacy",
        "legacy-v1",
        lambda _payload: lambda handle, time: observed.append((handle.event_id, time)),
    )
    target = PortableEngineHybrid(integration_step=1, callback_registry=target_registry)
    target.import_state(legacy_state)
    target.run_before(4)

    assert observed == [(1, 3)]


def test_portable_reference_cannot_address_native_registered_event():
    registry = CallbackRegistry()
    registry.register(
        "native",
        "native-v1",
        lambda _payload: lambda _handle, _tick: None,
    )
    engine = PortableEngineHybrid(integration_step=1, callback_registry=registry)
    engine.bind_run_identity("engine-run")
    native_handle = engine.schedule_registered_at(4, "native")
    forged = PortableEventRef("engine-run", native_handle.event_id)

    with pytest.raises(ValueError, match="does not identify a portable event"):
        engine.cancel_portable(forged)
    with pytest.raises(ValueError, match="does not identify a portable event"):
        engine.reschedule_portable(forged, 8)
