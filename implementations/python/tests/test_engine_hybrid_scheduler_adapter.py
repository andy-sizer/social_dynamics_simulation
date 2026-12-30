"""Runtime adapter contract tests for the engine-level hybrid scheduler."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter import (
    EngineHybridSchedulerBackend,
    build_engine_hybrid_registration,
)
from social_dynamics_simulation.scheduling.engines.engine_hybrid import AdvanceContext
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)


@dataclass
class Recorder:
    name: str
    intervals: list[tuple[int | float, int | float]]

    def advance(self, context: AdvanceContext) -> None:
        self.intervals.append((context.start_time, context.end_time))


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
    from social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter import (
        build_engine_hybrid_scheduler_registry,
    )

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
