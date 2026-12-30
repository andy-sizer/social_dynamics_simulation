"""Build the supported V3.0.2 scheduler catalogue in one runtime registry."""

# ruff: noqa: I001
from __future__ import annotations

from social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter import (
    ProcessProvider as EngineHybridProcessProvider,
    build_engine_hybrid_registration,
)
from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
    ProcessProvider as FixedStepProcessProvider,
    build_fixed_step_registration,
)
from social_dynamics_simulation.scheduling.adapters.mason_event_scheduler_adapter import (
    EventProvider as MasonEventProvider,
    build_mason_event_registration,
)
from social_dynamics_simulation.scheduling.adapters.mesa_hybrid_scheduler_adapter import (
    CallbackRegistryFactory as MesaCallbackRegistryFactory,
    ProcessProvider as MesaProcessProvider,
    build_mesa_hybrid_registration,
)
from social_dynamics_simulation.scheduling.runtime import SchedulerRegistry
from social_dynamics_simulation.application.model_history import (
    history_aware_v3_provider,
)
from social_dynamics_simulation.scheduling.adapters.simpy_process_scheduler_adapter import (
    ProcessProvider as SimPyProcessProvider,
    build_simpy_process_registration,
)

SUPPORTED_SCHEDULER_IDS = (
    "fixed_step",
    "mason_event",
    "simpy_process",
    "mesa_hybrid_abm",
    "engine_hybrid",
)


def build_v3_scheduler_registry(
    *,
    fixed_step_process_provider: FixedStepProcessProvider,
    mason_event_provider: MasonEventProvider,
    simpy_process_provider: SimPyProcessProvider,
    mesa_process_provider: MesaProcessProvider,
    engine_hybrid_process_provider: EngineHybridProcessProvider,
    default_scheduler_id: str = "fixed_step",
    mesa_callback_registry_factory: MesaCallbackRegistryFactory | None = None,
) -> SchedulerRegistry:
    """Create one registry containing all five supported scheduler adapters.

    Each provider maps authoritative application state into a fresh native
    scheduler instance for one run. The providers are kept separate because
    each prototype has a different execution model and native API.
    """
    if default_scheduler_id not in SUPPORTED_SCHEDULER_IDS:
        supported = ", ".join(SUPPORTED_SCHEDULER_IDS)
        raise ValueError(f"default_scheduler_id must be one of: {supported}")

    providers = (
        ("fixed_step_process_provider", fixed_step_process_provider),
        ("mason_event_provider", mason_event_provider),
        ("simpy_process_provider", simpy_process_provider),
        ("mesa_process_provider", mesa_process_provider),
        ("engine_hybrid_process_provider", engine_hybrid_process_provider),
    )
    for name, provider in providers:
        if not callable(provider):
            raise TypeError(f"{name} must be callable")
    if mesa_callback_registry_factory is not None and not callable(
        mesa_callback_registry_factory
    ):
        raise TypeError("mesa_callback_registry_factory must be callable")

    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registrations = (
        build_fixed_step_registration(fixed_step_process_provider),
        build_mason_event_registration(mason_event_provider),
        build_simpy_process_registration(simpy_process_provider),
        build_mesa_hybrid_registration(
            mesa_process_provider,
            callback_registry_factory=mesa_callback_registry_factory,
        ),
        build_engine_hybrid_registration(engine_hybrid_process_provider),
    )
    for registration in registrations:
        registry.register(registration)

    return registry


def build_v3_model_scheduler_registry(
    *,
    fixed_step_process_provider: FixedStepProcessProvider,
    mason_event_provider: MasonEventProvider,
    simpy_process_provider: SimPyProcessProvider,
    mesa_process_provider: MesaProcessProvider,
    engine_hybrid_process_provider: EngineHybridProcessProvider,
    default_scheduler_id: str = "fixed_step",
    mesa_callback_registry_factory: MesaCallbackRegistryFactory | None = None,
) -> SchedulerRegistry:
    """Build the five-scheduler registry with mandatory V3 history binding.

    Runs created through this registry must use V3ModelProviderState as their
    initial model state. Each backend binds the complete producer bundle before
    invoking the application's scheduler-specific provider. This same boundary
    is re-entered when a target backend is initialized during a scheduler
    switch and when a backend is initialized during checkpoint restoration.
    """
    return build_v3_scheduler_registry(
        fixed_step_process_provider=history_aware_v3_provider(
            fixed_step_process_provider
        ),
        mason_event_provider=history_aware_v3_provider(mason_event_provider),
        simpy_process_provider=history_aware_v3_provider(simpy_process_provider),
        mesa_process_provider=history_aware_v3_provider(mesa_process_provider),
        engine_hybrid_process_provider=history_aware_v3_provider(
            engine_hybrid_process_provider
        ),
        default_scheduler_id=default_scheduler_id,
        mesa_callback_registry_factory=mesa_callback_registry_factory,
    )
