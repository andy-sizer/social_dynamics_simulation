"""Runtime adapter contract tests for the engine-level hybrid scheduler."""

from dataclasses import dataclass

import pytest

from engine_hybrid_scheduler_adapter import (
    EngineHybridSchedulerBackend,
    build_engine_hybrid_registration,
)
from engine_hybrid import AdvanceContext
from scheduler_runtime import RunConfig, SchedulerRegistry, SchedulerRuntime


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

    def provider(simulation_state, engine):
        assert simulation_state is state
        engine.register(Recorder("continuous", intervals))
        engine.schedule_at(0.5, lambda handle, time: trace.append(time))

    registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    registry.register(build_engine_hybrid_registration(provider))
    run = SchedulerRuntime(registry).create_run(initial_state=state)
    run.scheduler.advance_to(1)

    assert run.scheduler_id == "engine_hybrid"
    assert intervals == [(0, 0.5), (0.5, 1)]
    assert trace == [0.5]
    assert run.scheduler.current_time == 1


def test_explicit_selection_and_integration_step_option_are_applied():
    seen = []

    def provider(state, engine):
        seen.append(engine)

    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(build_engine_hybrid_registration(provider))
    run = SchedulerRuntime(registry).create_run(
        RunConfig("engine_hybrid", {"integration_step": 0.25})
    )
    run.scheduler.advance_to(0.5)
    assert run.scheduler_id == "engine_hybrid"
    assert run.scheduler.current_time == 0.5
    assert seen[0]._integration_step == 0.25


def test_each_runtime_run_gets_an_independent_engine_instance():
    registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    registry.register(build_engine_hybrid_registration(lambda state, engine: None))
    runtime = SchedulerRuntime(registry)
    first = runtime.create_run()
    second = runtime.create_run()
    assert first.scheduler is not second.scheduler
    assert first.scheduler._engine is not second.scheduler._engine


def test_unsupported_factory_options_are_rejected():
    registry = SchedulerRegistry(default_scheduler_id="engine_hybrid")
    registry.register(build_engine_hybrid_registration(lambda state, engine: None))
    with pytest.raises(ValueError, match="unsupported engine hybrid"):
        SchedulerRuntime(registry).create_run(
            RunConfig(options={"step_size": 2})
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
