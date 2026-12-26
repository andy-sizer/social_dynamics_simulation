"""Runtime adapter contract tests for the engine-level hybrid scheduler."""

from dataclasses import dataclass

import pytest

from engine_hybrid import AdvanceContext
from engine_hybrid_scheduler_adapter import (
    EngineHybridSchedulerBackend,
    build_engine_hybrid_registration,
)
from scheduler_runtime import (\n    RunConfig,\n    RuntimeErrorCode,\n    RuntimeLifecycleError,\n    SchedulerRegistry,\n    SchedulerRuntime,\n)



class CheckpointableAdvanceProcess:
    name = "checkpoint-advance"
    checkpoint_process_id = "engine-advance"
    checkpoint_state_schema_version = "engine-advance-v1"

    def __init__(self, state):
        self.state = state
        self.last_end = 0

    def advance(self, context):
        self.state["elapsed"] += context.delta
        self.last_end = context.end_time

    def export_checkpoint_state(self):
        return {"last_end": self.last_end}

    def restore_checkpoint_state(self, payload):
        self.last_end = payload["last_end"]


class CheckpointableEngineEvent:
    checkpoint_callback_id = "engine-event"
    checkpoint_state_schema_version = "engine-event-v1"

    def __init__(self, state, label):
        self.state = state
        self.label = label

    def __call__(self, handle, time):
        self.state["events"].append((self.label, time))

    def export_checkpoint_state(self):
        return {"label": self.label}


class EngineModelCodec:
    model_id = "engine-checkpoint-model"
    model_version = "1"
    state_schema_version = "engine-checkpoint-model-v1"

    def encode_state(self, state):
        return {
            "elapsed": state["elapsed"],
            "events": [list(item) for item in state["events"]],
        }

    def decode_state(self, payload):
        return {
            "elapsed": payload["elapsed"],
            "events": [tuple(item) for item in payload["events"]],
        }


def checkpoint_engine_provider(run_context, engine):
    state = run_context.simulation_state
    engine.register(CheckpointableAdvanceProcess(state))
    engine.schedule_at(3, CheckpointableEngineEvent(state, "boundary"))


def checkpoint_engine_process_resolver(run_context, process_id, schema_version, state):
    if process_id != "engine-advance" or schema_version != "engine-advance-v1":
        raise ValueError("unknown engine process codec")
    return CheckpointableAdvanceProcess(run_context.simulation_state)


def checkpoint_engine_callback_resolver(run_context, callback_id, schema_version, state):
    if callback_id != "engine-event" or schema_version != "engine-event-v1":
        raise ValueError("unknown engine callback codec")
    return CheckpointableEngineEvent(run_context.simulation_state, state["label"])


@dataclass
class Recorder:
    name: str
    intervals: list[tuple[int | float, int | float]]

    def advance(self, context: AdvanceContext) -> None:
        self.intervals.append((context.start_time, context.end_time))



def test_engine_hybrid_checkpoint_restore_matches_uninterrupted_execution():
    provider_calls = []

    def tracked_provider(context, engine):
        provider_calls.append(context.simulation_state)
        checkpoint_engine_provider(context, engine)

    def registry():
        result = SchedulerRegistry(default_scheduler_id="engine_hybrid")
        result.register(
            build_engine_hybrid_registration(
                tracked_provider,
                process_resolver=checkpoint_engine_process_resolver,
                callback_resolver=checkpoint_engine_callback_resolver,
            ),
            make_default=True,
        )
        return result

    initial_state = {"elapsed": 0, "events": []}
    original_runtime = SchedulerRuntime(registry())
    created = original_runtime.create_run(
        RunConfig(options={"integration_step": 2}, rng_seed=4321),
        initial_state=initial_state,
    )
    original_runtime.start_run(created.run_id)
    original_runtime.advance_run(created.run_id, 2)
    checkpoint = original_runtime.create_checkpoint(created.run_id, EngineModelCodec())

    original_runtime.advance_run(created.run_id, 5)
    expected_state = {
        "elapsed": initial_state["elapsed"],
        "events": list(initial_state["events"]),
    }

    restored_runtime = SchedulerRuntime(registry())
    restored = restored_runtime.restore_checkpoint(checkpoint, EngineModelCodec())
    assert restored.tick == 2
    assert restored.state == "paused"
    assert len(provider_calls) == 1
    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 5)
    restored_state = restored_runtime._record(restored.run_id).context.simulation_state

    assert restored_state == expected_state
    assert restored_state == {"elapsed": 5, "events": [("boundary", 3)]}


def test_engine_registration_requires_explicit_process_and_callback_resolvers():
    registration = build_engine_hybrid_registration(
        checkpoint_engine_provider,
        process_resolver=checkpoint_engine_process_resolver,
        callback_resolver=checkpoint_engine_callback_resolver,
    )
    assert registration.supports_state_export is True
    assert registration.supports_state_import is True


def test_engine_checkpoint_fails_closed_for_process_without_state_codec():
    registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    registry.register(
        build_engine_hybrid_registration(
            lambda context, engine: engine.register(Recorder("opaque", [])),
            process_resolver=checkpoint_engine_process_resolver,
            callback_resolver=checkpoint_engine_callback_resolver,
        ),
        make_default=True,
    )
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(
        RunConfig(rng_seed=5), initial_state={"elapsed": 0, "events": []}
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)

    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.create_checkpoint(created.run_id, EngineModelCodec())
    assert error.value.code == RuntimeErrorCode.CHECKPOINT_UNSUPPORTED


def test_registration_exposes_engine_hybrid_capabilities():
    registration = build_engine_hybrid_registration(lambda state, engine: None)
    assert registration.scheduler_id == "engine_hybrid"
    assert "positive_duration_time_advance" in registration.capabilities
    assert "event_time_splitting" in registration.capabilities
    assert not registration.supports_state_export
    assert not registration.supports_state_import


def test_runtime_selects_engine_hybrid_and_runs_provider_registered_work():
    trace = []
    intervals = []
    state = {"value": 0}

    def provider(run_context, engine):
        assert run_context.simulation_state is state
        assert run_context.rng.descriptor.root_seed == 1234
        engine.register(Recorder("continuous", intervals))
        engine.schedule_at(1, lambda handle, time: trace.append(time))

    registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    registry.register(build_engine_hybrid_registration(provider))
    runtime = SchedulerRuntime(registry)
    run = runtime.create_run(RunConfig(rng_seed=1234), initial_state=state)
    runtime.start_run(run.run_id)
    first_result = runtime.advance_run(run.run_id, 1)
    assert first_result.scheduler_actions_executed == 1
    assert trace == []
    second_result = runtime.advance_run(run.run_id, 2)
    assert second_result.scheduler_actions_executed == 2

    assert run.scheduler_id == "engine_hybrid"
    assert intervals == [(0, 1), (1, 2)]
    assert trace == [1]
    assert runtime.inspect_run(run.run_id).tick == 2


def test_explicit_selection_and_integration_step_option_are_applied():
    intervals = []

    def provider(state, engine):
        engine.register(Recorder("continuous", intervals))

    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(build_engine_hybrid_registration(provider))
    runtime = SchedulerRuntime(registry)
    run = runtime.create_run(
        RunConfig("engine_hybrid", {"integration_step": 1}, rng_seed=1234)
    )
    runtime.start_run(run.run_id)
    runtime.advance_run(run.run_id, 2)
    assert run.scheduler_id == "engine_hybrid"
    assert intervals == [(0, 1), (1, 2)]


def test_each_runtime_run_gets_an_independent_engine_instance():
    registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    registry.register(build_engine_hybrid_registration(lambda state, engine: None))
    runtime = SchedulerRuntime(registry)
    first = runtime.create_run(RunConfig(rng_seed=1234))
    second = runtime.create_run(RunConfig(rng_seed=1234))
    assert first.run_id != second.run_id


def test_unsupported_factory_options_are_rejected():
    registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    registry.register(build_engine_hybrid_registration(lambda state, engine: None))
    with pytest.raises(ValueError, match="unsupported engine hybrid"):
        SchedulerRuntime(registry).create_run(
            RunConfig(options={"step_size": 2}, rng_seed=1234)
        )


def test_backend_rejects_advance_before_initialization_and_double_initialization():
    backend = EngineHybridSchedulerBackend(lambda state, engine: None)
    with pytest.raises(RuntimeError, match="initialized before advancing"):
        backend.advance_to(1)
    backend.initialize({})
    with pytest.raises(RuntimeError, match="already initialized"):
        backend.initialize({})


def test_provider_validation_and_registration_options():
    with pytest.raises(TypeError, match="process_provider"):
        EngineHybridSchedulerBackend(None)
    with pytest.raises(TypeError, match="process_provider"):
        build_engine_hybrid_registration(None)


def test_standalone_registry_defaults_to_engine_hybrid():
    from engine_hybrid_scheduler_adapter import build_engine_hybrid_scheduler_registry

    registry = build_engine_hybrid_scheduler_registry(lambda state, engine: None)
    assert registry.default_scheduler_id == "engine_hybrid"
    run = SchedulerRuntime(registry).create_run(RunConfig(rng_seed=1234))
    assert run.scheduler_id == "engine_hybrid"


def test_adapter_reports_active_while_time_advance_process_exists():
    backend = EngineHybridSchedulerBackend(
        lambda state, engine: engine.register(Recorder("continuous", []))
    )
    backend.initialize({})
    assert backend.completion_status == "active"
    backend.close()
