"""Contract tests for the unified V3 scheduler registry factory."""

# ruff: noqa: I001

import pytest

from scheduler_runtime import RunConfig, SchedulerRuntime
from scheduler_registry_factory import (
    SUPPORTED_SCHEDULER_IDS,
    build_v3_scheduler_registry,
)


def make_registry(default_scheduler_id="fixed_step"):
    return build_v3_scheduler_registry(
        fixed_step_process_provider=lambda state: (),
        mason_event_provider=lambda state, scheduler: None,
        simpy_process_provider=lambda state, environment: None,
        mesa_process_provider=lambda state, scheduler: None,
        engine_hybrid_process_provider=lambda state, engine: None,
        default_scheduler_id=default_scheduler_id,
    )


def test_registry_discovers_all_five_supported_schedulers():
    registry = make_registry()
    available = tuple(item.scheduler_id for item in registry.available_schedulers())
    assert available == SUPPORTED_SCHEDULER_IDS


def test_fixed_step_is_the_default_and_any_registered_scheduler_is_selectable():
    runtime = SchedulerRuntime(make_registry())
    default_run = runtime.create_run(RunConfig(rng_seed=1234))
    assert default_run.scheduler_id == "fixed_step"
    assert default_run.state == "created"

    runs = [
        runtime.create_run(RunConfig(scheduler_id, rng_seed=1234))
        for scheduler_id in SUPPORTED_SCHEDULER_IDS
    ]
    assert tuple(run.scheduler_id for run in runs) == SUPPORTED_SCHEDULER_IDS
    assert len({run.run_id for run in runs}) == len(SUPPORTED_SCHEDULER_IDS)


def test_each_selected_scheduler_run_gets_a_separate_backend_instance():
    runtime = SchedulerRuntime(make_registry())
    runs = [
        runtime.create_run(RunConfig(scheduler_id, rng_seed=1234))
        for scheduler_id in SUPPORTED_SCHEDULER_IDS
    ]
    assert len({run.run_id for run in runs}) == len(runs)
    assert all(not hasattr(run, "scheduler") for run in runs)


def test_application_can_choose_a_different_default_scheduler():
    runtime = SchedulerRuntime(make_registry(default_scheduler_id="engine_hybrid"))
    run = runtime.create_run(RunConfig(rng_seed=1234))
    assert run.scheduler_id == "engine_hybrid"


def test_unknown_default_scheduler_is_rejected():
    with pytest.raises(ValueError, match="default_scheduler_id"):
        make_registry(default_scheduler_id="unknown")


@pytest.mark.parametrize(
    ("provider_name", "provider"),
    [
        ("fixed_step_process_provider", None),
        ("mason_event_provider", None),
        ("simpy_process_provider", None),
        ("mesa_process_provider", None),
        ("engine_hybrid_process_provider", None),
    ],
)
def test_non_callable_providers_are_rejected(provider_name, provider):
    providers = {
        "fixed_step_process_provider": lambda state: (),
        "mason_event_provider": lambda state, scheduler: None,
        "simpy_process_provider": lambda state, environment: None,
        "mesa_process_provider": lambda state, scheduler: None,
        "engine_hybrid_process_provider": lambda state, engine: None,
    }
    providers[provider_name] = provider
    with pytest.raises(TypeError, match=provider_name):
        build_v3_scheduler_registry(**providers)


@pytest.mark.parametrize("scheduler_id", SUPPORTED_SCHEDULER_IDS)
def test_all_five_adapters_obey_runtime_lifecycle_and_exclusive_horizon(scheduler_id):
    runtime = SchedulerRuntime(make_registry())
    run = runtime.create_run(RunConfig(scheduler_id, rng_seed=1234))
    assert run.state == "created"
    assert run.tick == 0
    assert runtime.start_run(run.run_id).state == "running"
    result = runtime.advance_run(run.run_id, 2)
    assert result.requested_target_tick == 2
    assert result.resulting_tick == 2
    assert result.outcome == "quiescent"
    stopped = runtime.stop_run(run.run_id)
    assert stopped.state == "stopped"
    assert stopped.tick == 2


@pytest.mark.parametrize("scheduler_id", SUPPORTED_SCHEDULER_IDS)
def test_all_five_adapters_support_idempotent_close_and_reject_reuse(scheduler_id):
    registry = make_registry()
    backend_config = RunConfig(scheduler_id, rng_seed=1234)
    _, backend = registry.create_backend(backend_config)
    backend.initialize(None)
    backend.close()
    backend.close()
    with pytest.raises(RuntimeError, match="closed"):
        backend.initialize(None)
