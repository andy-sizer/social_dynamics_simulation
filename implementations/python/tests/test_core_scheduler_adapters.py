"""Canonical scheduler adapter owners and legacy facade identity tests."""

# ruff: noqa: I001

from fixed_step_scheduler_adapter import (
    FixedStepSchedulerBackend as LegacyFixedStepSchedulerBackend,
    build_fixed_step_registration as Legacybuild_fixed_step_registration,
    build_default_scheduler_registry as Legacybuild_default_scheduler_registry,
)
from mason_event_scheduler_adapter import (
    MasonEventSchedulerBackend as LegacyMasonEventSchedulerBackend,
    build_mason_event_registration as Legacybuild_mason_event_registration,
    build_mason_scheduler_registry as Legacybuild_mason_scheduler_registry,
)
from mesa_hybrid_scheduler_adapter import (
    MesaHybridSchedulerBackend as LegacyMesaHybridSchedulerBackend,
    build_mesa_hybrid_registration as Legacybuild_mesa_hybrid_registration,
    build_mesa_hybrid_scheduler_registry as Legacybuild_mesa_hybrid_scheduler_registry,
)
from engine_hybrid_scheduler_adapter import (
    EngineHybridSchedulerBackend as LegacyEngineHybridSchedulerBackend,
    build_engine_hybrid_registration as Legacybuild_engine_hybrid_registration,
    build_engine_hybrid_scheduler_registry as Legacybuild_engine_hybrid_scheduler_registry,
)
from simpy_process_scheduler_adapter import (
    SimPyProcessSchedulerBackend as LegacySimPyProcessSchedulerBackend,
    build_simpy_process_registration as Legacybuild_simpy_process_registration,
    build_simpy_scheduler_registry as Legacybuild_simpy_scheduler_registry,
)
from fixed_step_mason_event_pump import (
    EVENT_PUMP_NAME as LegacyEVENT_PUMP_NAME,
    EVENT_PUMP_STAGE as LegacyEVENT_PUMP_STAGE,
    EVENT_PUMP_STATE_SCHEMA as LegacyEVENT_PUMP_STATE_SCHEMA,
    MasonEventPumpProcess as LegacyMasonEventPumpProcess,
    build_fixed_step_mason_event_process_provider as Legacybuild_fixed_step_mason_event_process_provider,
    build_fixed_step_mason_event_pump_registration as Legacybuild_fixed_step_mason_event_pump_registration,
)
from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
    FixedStepSchedulerBackend,
    build_fixed_step_registration,
    build_default_scheduler_registry,
)
from social_dynamics_simulation.scheduling.adapters.mason_event_scheduler_adapter import (
    MasonEventSchedulerBackend,
    build_mason_event_registration,
    build_mason_scheduler_registry,
)
from social_dynamics_simulation.scheduling.adapters.mesa_hybrid_scheduler_adapter import (
    MesaHybridSchedulerBackend,
    build_mesa_hybrid_registration,
    build_mesa_hybrid_scheduler_registry,
)
from social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter import (
    EngineHybridSchedulerBackend,
    build_engine_hybrid_registration,
    build_engine_hybrid_scheduler_registry,
)
from social_dynamics_simulation.scheduling.adapters.simpy_process_scheduler_adapter import (
    SimPyProcessSchedulerBackend,
    build_simpy_process_registration,
    build_simpy_scheduler_registry,
)
from social_dynamics_simulation.scheduling.adapters.fixed_step_mason_event_pump import (
    EVENT_PUMP_NAME,
    EVENT_PUMP_STAGE,
    EVENT_PUMP_STATE_SCHEMA,
    MasonEventPumpProcess,
    build_fixed_step_mason_event_process_provider,
    build_fixed_step_mason_event_pump_registration,
)

def test_legacy_adapter_facades_reexport_canonical_objects():
    assert LegacyFixedStepSchedulerBackend is FixedStepSchedulerBackend
    assert Legacybuild_fixed_step_registration is build_fixed_step_registration
    assert Legacybuild_default_scheduler_registry is build_default_scheduler_registry
    assert LegacyMasonEventSchedulerBackend is MasonEventSchedulerBackend
    assert Legacybuild_mason_event_registration is build_mason_event_registration
    assert Legacybuild_mason_scheduler_registry is build_mason_scheduler_registry
    assert LegacyMesaHybridSchedulerBackend is MesaHybridSchedulerBackend
    assert Legacybuild_mesa_hybrid_registration is build_mesa_hybrid_registration
    assert Legacybuild_mesa_hybrid_scheduler_registry is build_mesa_hybrid_scheduler_registry
    assert LegacyEngineHybridSchedulerBackend is EngineHybridSchedulerBackend
    assert Legacybuild_engine_hybrid_registration is build_engine_hybrid_registration
    assert Legacybuild_engine_hybrid_scheduler_registry is build_engine_hybrid_scheduler_registry
    assert LegacySimPyProcessSchedulerBackend is SimPyProcessSchedulerBackend
    assert Legacybuild_simpy_process_registration is build_simpy_process_registration
    assert Legacybuild_simpy_scheduler_registry is build_simpy_scheduler_registry
    assert LegacyEVENT_PUMP_NAME is EVENT_PUMP_NAME
    assert LegacyEVENT_PUMP_STAGE is EVENT_PUMP_STAGE
    assert LegacyEVENT_PUMP_STATE_SCHEMA is EVENT_PUMP_STATE_SCHEMA
    assert LegacyMasonEventPumpProcess is MasonEventPumpProcess
    assert Legacybuild_fixed_step_mason_event_process_provider is build_fixed_step_mason_event_process_provider
    assert Legacybuild_fixed_step_mason_event_pump_registration is build_fixed_step_mason_event_pump_registration
