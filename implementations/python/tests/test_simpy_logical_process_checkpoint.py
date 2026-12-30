"""Runtime checkpoint tests for explicit SimPy-style logical processes."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.core.persistence.checkpointing import StateCodecRegistry
from social_dynamics_simulation.scheduling.adapters.simpy_process_scheduler_adapter import (
    SimPyProcessSchedulerBackend,
    build_simpy_process_registration,
)
from social_dynamics_simulation.scheduling.engines.logical_process_des import (
    LogicalProcessFactoryRegistry,
    ProcessComplete,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)


@dataclass
class WorkerProcess:
    state: dict
    environment: object
    process_id: str
    factory_payload: dict
    state_schema_version: str = "worker-state-v1"
    stage: int = 0

    def resume(self, value, now):
        if self.stage == 0:
            self.state["trace"].append((self.process_id, "start", now))
            self.stage = 1
            return self.environment.timeout(self.factory_payload["delay"])
        if self.stage == 1:
            self.state["trace"].append((self.process_id, "timeout", now))
            self.stage = 2
            return self.environment.event_by_id(self.factory_payload["event_id"])
        if self.stage == 2:
            self.state["trace"].append((self.process_id, "event", now, value))
            self.stage = 3
            return ProcessComplete("finished")
        raise RuntimeError("worker resumed after completion")

    def export_state(self):
        return {"stage": self.stage}

    def import_state(self, payload):
        self.stage = payload["stage"]


@dataclass
class SignalProcess:
    state: dict
    environment: object
    process_id: str
    factory_payload: dict
    state_schema_version: str = "signal-state-v1"
    stage: int = 0

    def resume(self, value, now):
        if self.stage == 0:
            self.state["trace"].append((self.process_id, "start", now))
            self.stage = 1
            return self.environment.timeout(self.factory_payload["delay"])
        if self.stage == 1:
            self.state["trace"].append((self.process_id, "trigger", now))
            self.environment.event_by_id(self.factory_payload["event_id"]).succeed(
                self.factory_payload["value"]
            )
            self.stage = 2
            return ProcessComplete("sent")
        raise RuntimeError("signal process resumed after completion")

    def export_state(self):
        return {"stage": self.stage}

    def import_state(self, payload):
        self.stage = payload["stage"]


class TraceStateCodec:
    component_id = "logical-trace"
    schema_version = "logical-trace-v1"

    def encode(self, state):
        return {"trace": [list(item) for item in state["trace"]]}

    def decode(self, payload):
        return {"trace": [tuple(item) for item in payload["trace"]]}


def registry_factory(run_context):
    registry = LogicalProcessFactoryRegistry()
    registry.register(
        "worker",
        "worker-factory-v1",
        lambda context, environment, process_id, payload: WorkerProcess(
            context.simulation_state, environment, process_id, dict(payload)
        ),
    )
    registry.register(
        "signal",
        "signal-factory-v1",
        lambda context, environment, process_id, payload: SignalProcess(
            context.simulation_state, environment, process_id, dict(payload)
        ),
    )
    return registry


def provider_factory(event_holder):
    def provider(run_context, environment):
        event = environment.event()
        event_holder.append(event)
        for process_id in ("worker-a", "worker-b"):
            environment.process(
                process_id,
                "worker",
                "worker-factory-v1",
                {"event_id": event.event_id, "delay": 2},
            )

    return provider


@pytest.mark.parametrize("split_tick", [1, 2, 3])
def test_logical_process_checkpoint_restore_preserves_timeout_waiters_and_resume_order(
    split_tick,
):
    config = RunConfig(scheduler_id="simpy_process", rng_seed=9917)
    source_state = {"trace": []}
    source_events = []
    source_registry = SchedulerRegistry(default_scheduler_id="simpy_process")
    source_registry.register(
        build_simpy_process_registration(
            provider_factory(source_events),
            logical_process_registry_factory=registry_factory,
        )
    )
    source_runtime = SchedulerRuntime(source_registry)
    source_run = source_runtime.create_run(config, initial_state=source_state)
    source_runtime.start_run(source_run.run_id)
    source_runtime.advance_run(source_run.run_id, split_tick)

    # Trigger at a safe point. Depending on the split, processes are either
    # waiting on timeouts or already registered as event waiters.
    source_events[0].succeed("wake")

    codecs = StateCodecRegistry([TraceStateCodec()])
    checkpoint = source_runtime.checkpoint_run(
        source_run.run_id,
        state_codecs=codecs,
        model_components={"logical-trace": source_state},
    )
    source_runtime.advance_run(source_run.run_id, 5)
    uninterrupted = list(source_state["trace"])

    restored_state_holder = []
    restored_registry = SchedulerRegistry(default_scheduler_id="simpy_process")
    restored_registry.register(
        build_simpy_process_registration(
            provider_factory([]),
            logical_process_registry_factory=registry_factory,
        )
    )
    restored_runtime = SchedulerRuntime(restored_registry)

    def restore_model(decoded):
        state = decoded["logical-trace"]
        restored_state_holder.append(state)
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

    assert restored_state_holder[0] is not source_state
    assert restored_state_holder[0]["trace"] == uninterrupted
    assert restored_state_holder[0]["trace"][-2:] == [
        ("worker-a", "event", max(2, split_tick), "wake"),
        ("worker-b", "event", max(2, split_tick), "wake"),
    ]


def test_portable_simpy_registration_advertises_support_only_for_logical_process_mode():
    portable = build_simpy_process_registration(
        provider_factory([]), logical_process_registry_factory=registry_factory
    )
    legacy = build_simpy_process_registration(provider_factory([]))

    assert portable.supports_state_export is True
    assert portable.supports_state_import is True
    assert legacy.supports_state_export is False
    assert legacy.supports_state_import is False


def test_logical_process_restore_rejects_unknown_factory_before_importing_process_state():
    event_holder = []
    state = {"trace": []}
    backend = SimPyProcessSchedulerBackend(
        provider_factory(event_holder), registry_factory
    )
    context = type("Context", (), {"simulation_state": state})()
    backend.initialize(context)
    backend.advance_to(1)
    scheduler_state = backend.export_state()
    scheduler_state["processes"][0]["process_type_id"] = "unknown-process"

    with pytest.raises(ValueError, match="unknown process factory"):
        backend.import_state(scheduler_state)


def test_logical_process_environment_exports_data_not_generator_frames():
    from social_dynamics_simulation.scheduling.engines.logical_process_des import (
        LogicalProcessEnvironment,
    )

    state = {"trace": []}
    context = type("Context", (), {"simulation_state": state})()
    environment = LogicalProcessEnvironment(registry_factory(context), context)
    event = environment.event()
    environment.process(
        "worker-a",
        "worker",
        "worker-factory-v1",
        {"event_id": event.event_id, "delay": 2},
    )
    exported = environment.export_state()

    assert exported["processes"][0]["suspension"]["kind"] == "runnable"
    assert "generator" not in exported["processes"][0]
    assert exported["events"][0]["triggered"] is False


def test_logical_process_restore_preserves_untriggered_event_waiter_order():
    config = RunConfig(scheduler_id="simpy_process", rng_seed=8812)
    source_state = {"trace": []}

    def provider(run_context, environment):
        event = environment.event()
        payload = {"event_id": event.event_id, "delay": 2}
        environment.process("worker-a", "worker", "worker-factory-v1", payload)
        environment.process("worker-b", "worker", "worker-factory-v1", payload)
        environment.process(
            "signal",
            "signal",
            "signal-factory-v1",
            {"event_id": event.event_id, "delay": 4, "value": "wake"},
        )

    source_registry = SchedulerRegistry(default_scheduler_id="simpy_process")
    source_registry.register(
        build_simpy_process_registration(
            provider, logical_process_registry_factory=registry_factory
        )
    )
    source_runtime = SchedulerRuntime(source_registry)
    source_run = source_runtime.create_run(config, initial_state=source_state)
    source_runtime.start_run(source_run.run_id)
    source_runtime.advance_run(source_run.run_id, 3)

    codecs = StateCodecRegistry([TraceStateCodec()])
    checkpoint = source_runtime.checkpoint_run(
        source_run.run_id,
        state_codecs=codecs,
        model_components={"logical-trace": source_state},
    )
    source_runtime.advance_run(source_run.run_id, 6)
    uninterrupted = list(source_state["trace"])

    restored_registry = SchedulerRegistry(default_scheduler_id="simpy_process")
    restored_registry.register(
        build_simpy_process_registration(
            provider, logical_process_registry_factory=registry_factory
        )
    )
    restored_runtime = SchedulerRuntime(restored_registry)
    restored_states = []

    def restore_model(decoded):
        state = decoded["logical-trace"]
        restored_states.append(state)
        return state

    restored = restored_runtime.restore_checkpoint(
        checkpoint,
        config=config,
        state_codecs=codecs,
        model_state_factory=restore_model,
    )
    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 6)

    assert restored_states[0]["trace"] == uninterrupted
    assert restored_states[0]["trace"][-3:] == [
        ("signal", "trigger", 4),
        ("worker-a", "event", 4, "wake"),
        ("worker-b", "event", 4, "wake"),
    ]
