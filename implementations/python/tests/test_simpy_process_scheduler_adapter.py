"""Contract tests for the SimPy-style runtime scheduler adapter."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.scheduling.adapters.simpy_process_scheduler_adapter import (
    SimPyProcessSchedulerBackend,
    build_simpy_process_registration,
    build_simpy_scheduler_registry,
)
from social_dynamics_simulation.scheduling.engines.process_des import Environment
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)


@dataclass
class CounterState:
    values: list[tuple[str, int | float]]


def provider(run_context, environment: Environment) -> None:
    state = getattr(run_context, "simulation_state", run_context)

    def worker():
        state.values.append(("start", environment.now))
        yield environment.timeout(2)
        state.values.append(("after-2", environment.now))
        yield environment.timeout(1)
        state.values.append(("after-3", environment.now))

    environment.process(worker())


def test_adapter_advances_to_absolute_exclusive_horizon():
    state = CounterState([])
    backend = SimPyProcessSchedulerBackend(provider)
    backend.initialize(state)
    assert backend.completion_status == "active"
    assert backend.advance_to(2) == 1
    assert state.values == [("start", 0)]
    assert backend.current_time == 2
    assert backend.advance_to(3) == 1
    assert state.values == [("start", 0), ("after-2", 2)]
    assert backend.advance_to(4) == 1
    assert state.values == [("start", 0), ("after-2", 2), ("after-3", 3)]


def test_adapter_rejects_advance_before_initialization():
    backend = SimPyProcessSchedulerBackend(provider)
    with pytest.raises(RuntimeError, match="initialized"):
        backend.advance_to(1)


def test_adapter_can_only_be_initialized_once():
    backend = SimPyProcessSchedulerBackend(provider)
    backend.initialize(CounterState([]))
    with pytest.raises(RuntimeError, match="already initialized"):
        backend.initialize(CounterState([]))


def test_process_provider_receives_authoritative_state_and_environment():
    seen = []
    state = CounterState([])

    def process_provider(model_state, environment):
        seen.append((model_state, environment))

        def worker():
            yield environment.timeout(1)
            model_state.values.append(("signal", environment.now))

        environment.process(worker())

    backend = SimPyProcessSchedulerBackend(process_provider)
    backend.initialize(state)
    backend.advance_to(1)
    assert state.values == []
    backend.advance_to(2)
    assert seen[0][0] is state
    assert isinstance(seen[0][1], Environment)
    assert state.values == [("signal", 1)]


def test_registration_builds_backend_for_runtime_registry():
    state = CounterState([])
    registry = SchedulerRegistry()
    registry.register(build_simpy_process_registration(provider), make_default=True)
    runtime = SchedulerRuntime(registry)
    run = runtime.create_run(RunConfig(rng_seed=1234), initial_state=state)
    runtime.start_run(run.run_id)
    runtime.advance_run(run.run_id, 3)
    assert state.values == [("start", 0), ("after-2", 2)]
    runtime.advance_run(run.run_id, 4)
    assert run.scheduler_id == "simpy_process"
    assert state.values == [("start", 0), ("after-2", 2), ("after-3", 3)]
    assert registry.available_schedulers()[0].is_default is True


def test_explicit_selection_works_when_another_scheduler_is_default():
    state = CounterState([])
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(build_simpy_process_registration(provider))
    runtime = SchedulerRuntime(registry)
    run = runtime.create_run(
        RunConfig(scheduler_id="simpy_process", rng_seed=1234), initial_state=state
    )
    runtime.start_run(run.run_id)
    runtime.advance_run(run.run_id, 4)
    assert run.scheduler_id == "simpy_process"
    assert state.values[-1] == ("after-3", 3)


def test_each_run_gets_an_independent_process_environment():
    states = [CounterState([]), CounterState([])]
    registry = SchedulerRegistry()
    registry.register(build_simpy_process_registration(provider), make_default=True)
    runtime = SchedulerRuntime(registry)
    first = runtime.create_run(RunConfig(rng_seed=1234), initial_state=states[0])
    second = runtime.create_run(RunConfig(rng_seed=1234), initial_state=states[1])
    runtime.start_run(first.run_id)
    runtime.start_run(second.run_id)
    runtime.advance_run(first.run_id, 3)
    runtime.advance_run(second.run_id, 4)
    assert first.run_id != second.run_id
    assert runtime.inspect_run(first.run_id).tick == 3
    assert runtime.inspect_run(second.run_id).tick == 4
    assert states[0].values == [("start", 0), ("after-2", 2)]
    assert states[1].values == [("start", 0), ("after-2", 2), ("after-3", 3)]


def test_process_failure_is_exposed_and_not_masked():
    def failing_provider(state, environment):
        def worker():
            raise LookupError("provider process failed")
            yield environment.timeout(1)

        environment.process(worker())

    backend = SimPyProcessSchedulerBackend(failing_provider)
    backend.initialize(CounterState([]))
    with pytest.raises(LookupError, match="provider process failed"):
        backend.advance_to(1)
    assert backend.failed is True


def test_registration_does_not_claim_state_transfer_support():
    registration = build_simpy_process_registration(provider)
    assert registration.supports_state_export is False
    assert registration.supports_state_import is False


def test_registry_builder_can_register_simpy_as_default():
    registry = build_simpy_scheduler_registry(
        provider, default_scheduler_id="simpy_process"
    )
    assert registry.default_scheduler_id == "simpy_process"
    assert registry.available_schedulers()[0].is_default is True


def test_registry_builder_rejects_blank_default_id():
    with pytest.raises(ValueError, match="non-empty string"):
        build_simpy_scheduler_registry(provider, default_scheduler_id=" ")


def test_adapter_distinguishes_live_waiter_quiescence_from_completion():
    event_holder = []

    def waiting_provider(state, environment):
        event = environment.event()
        event_holder.append(event)

        def waiter():
            yield event

        environment.process(waiter())

    backend = SimPyProcessSchedulerBackend(waiting_provider)
    backend.initialize(CounterState([]))
    assert backend.advance_to(1) == 1
    assert backend.completion_status == "quiescent"
    event_holder[0].succeed("resume")
    assert backend.advance_to(2) == 1
    assert backend.completion_status == "completed"


def test_adapter_cleanup_is_idempotent_and_prevents_reuse():
    backend = SimPyProcessSchedulerBackend(provider)
    backend.initialize(CounterState([]))
    backend.close()
    backend.close()
    with pytest.raises(RuntimeError, match="initialized"):
        backend.advance_to(1)
