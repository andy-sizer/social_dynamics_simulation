"""Cross-adapter checkpoint capability declarations and registry visibility."""

import pytest

from social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter import (
    build_engine_hybrid_registration,
)
from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
    build_fixed_step_registration,
)
from social_dynamics_simulation.scheduling.adapters.mason_event_scheduler_adapter import (
    build_mason_event_registration,
)
from social_dynamics_simulation.scheduling.adapters.mesa_hybrid_scheduler_adapter import (
    build_mesa_hybrid_registration,
)
from social_dynamics_simulation.scheduling.adapters.simpy_process_scheduler_adapter import (
    build_simpy_process_registration,
)
from social_dynamics_simulation.scheduling.runtime import (
    SchedulerRegistry,
    SchedulerRuntime,
)


@pytest.fixture
def provider():
    return lambda *args, **kwargs: None


@pytest.mark.parametrize(
    ("builder", "scheduler_id", "supports_export", "supports_import"),
    [
        (build_fixed_step_registration, "fixed_step", True, True),
        (build_simpy_process_registration, "simpy_process", False, False),
        (build_mason_event_registration, "mason_event", False, False),
        (build_mesa_hybrid_registration, "mesa_hybrid_abm", False, False),
        (build_engine_hybrid_registration, "engine_hybrid", False, False),
    ],
)
def test_scheduler_checkpoint_capability_declarations_are_explicit(
    provider, builder, scheduler_id, supports_export, supports_import
):
    registration = builder(provider)

    assert registration.scheduler_id == scheduler_id
    assert registration.supports_state_export is supports_export
    assert registration.supports_state_import is supports_import


def test_all_five_scheduler_capabilities_are_visible_without_selecting_a_winner(
    provider,
):
    registrations = (
        build_fixed_step_registration(provider),
        build_simpy_process_registration(provider),
        build_mason_event_registration(provider),
        build_mesa_hybrid_registration(provider),
        build_engine_hybrid_registration(provider),
    )
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    for registration in registrations:
        registry.register(registration)

    SchedulerRuntime(registry)
    available = {item.scheduler_id: item for item in registry.available_schedulers()}

    assert set(available) == {
        "fixed_step",
        "simpy_process",
        "mason_event",
        "mesa_hybrid_abm",
        "engine_hybrid",
    }
    assert available["fixed_step"].supports_state_export is True
    assert available["fixed_step"].supports_state_import is True
    for scheduler_id in (
        "simpy_process",
        "mason_event",
        "mesa_hybrid_abm",
        "engine_hybrid",
    ):
        assert available[scheduler_id].supports_state_export is False
        assert available[scheduler_id].supports_state_import is False
    assert available["fixed_step"].is_default is True
    assert sum(item.is_default for item in available.values()) == 1


@pytest.mark.parametrize(
    ("builder", "scheduler_id"),
    [
        (build_simpy_process_registration, "simpy_process"),
        (build_mason_event_registration, "mason_event"),
        (build_mesa_hybrid_registration, "mesa_hybrid_abm"),
        (build_engine_hybrid_registration, "engine_hybrid"),
    ],
)
def test_runtime_fails_closed_when_checkpointing_unsupported_schedulers(
    provider, builder, scheduler_id
):
    from social_dynamics_simulation.core.persistence.checkpointing import (
        StateCodecRegistry,
    )
    from social_dynamics_simulation.scheduling.runtime import (
        RunConfig,
        RuntimeErrorCode,
        RuntimeLifecycleError,
        SchedulerRuntime,
    )

    registry = SchedulerRegistry(default_scheduler_id=scheduler_id)
    registry.register(builder(provider))
    runtime = SchedulerRuntime(registry)
    run = runtime.create_run(RunConfig(scheduler_id=scheduler_id, rng_seed=73))
    runtime.start_run(run.run_id)

    with pytest.raises(RuntimeLifecycleError) as error:
        runtime.checkpoint_run(
            run.run_id,
            state_codecs=StateCodecRegistry(),
            model_components={},
        )

    assert error.value.code == RuntimeErrorCode.ADAPTER_CONTRACT
    assert "does not support checkpoint export and import" in str(error.value)
