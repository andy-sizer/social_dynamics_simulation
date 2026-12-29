"""Canonical scheduler adapter owners and complete legacy facade exports."""

# ruff: noqa: I001

import engine_hybrid_scheduler_adapter as legacy_engine
import fixed_step_mason_event_pump as legacy_pump
import fixed_step_scheduler_adapter as legacy_fixed
import mason_event_scheduler_adapter as legacy_mason
import mesa_hybrid_scheduler_adapter as legacy_mesa
import simpy_process_scheduler_adapter as legacy_simpy
import social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter as canonical_engine
import social_dynamics_simulation.scheduling.adapters.fixed_step_mason_event_pump as canonical_pump
import social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter as canonical_fixed
import social_dynamics_simulation.scheduling.adapters.mason_event_scheduler_adapter as canonical_mason
import social_dynamics_simulation.scheduling.adapters.mesa_hybrid_scheduler_adapter as canonical_mesa
import social_dynamics_simulation.scheduling.adapters.simpy_process_scheduler_adapter as canonical_simpy


def test_legacy_adapter_facades_reexport_all_public_contracts():
    for name in (
        "FixedStepSchedulerBackend",
        "ProcessProvider",
        "build_fixed_step_registration",
        "build_default_scheduler_registry",
    ):
        assert getattr(legacy_fixed, name) is getattr(canonical_fixed, name)

    for name in (
        "MasonEventSchedulerBackend",
        "EventProvider",
        "CallbackRegistryFactory",
        "build_mason_event_registration",
        "build_mason_scheduler_registry",
    ):
        assert getattr(legacy_mason, name) is getattr(canonical_mason, name)

    for name in (
        "MesaHybridSchedulerBackend",
        "ProcessProvider",
        "CallbackRegistryFactory",
        "build_mesa_hybrid_registration",
        "build_mesa_hybrid_scheduler_registry",
    ):
        assert getattr(legacy_mesa, name) is getattr(canonical_mesa, name)

    for name in (
        "EngineHybridSchedulerBackend",
        "ProcessProvider",
        "CallbackRegistryFactory",
        "build_engine_hybrid_registration",
        "build_engine_hybrid_scheduler_registry",
    ):
        assert getattr(legacy_engine, name) is getattr(canonical_engine, name)

    for name in (
        "SimPyProcessSchedulerBackend",
        "ProcessProvider",
        "LogicalProcessRegistryFactory",
        "build_simpy_process_registration",
        "build_simpy_scheduler_registry",
    ):
        assert getattr(legacy_simpy, name) is getattr(canonical_simpy, name)

    for name in (
        "EVENT_PUMP_NAME",
        "EVENT_PUMP_STAGE",
        "EVENT_PUMP_STATE_SCHEMA",
        "MasonEventPumpProcess",
        "EventProvider",
        "CallbackRegistryFactory",
        "build_fixed_step_mason_event_process_provider",
        "build_fixed_step_mason_event_pump_registration",
    ):
        assert getattr(legacy_pump, name) is getattr(canonical_pump, name)
