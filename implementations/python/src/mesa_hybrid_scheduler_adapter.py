"""Compatibility facade for the canonical scheduler adapter."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.adapters.mesa_hybrid_scheduler_adapter import (
    MesaHybridSchedulerBackend,
    ProcessProvider,
    CallbackRegistryFactory,
    build_mesa_hybrid_registration,
    build_mesa_hybrid_scheduler_registry,
)

__all__ = [
    "MesaHybridSchedulerBackend",
    "ProcessProvider",
    "CallbackRegistryFactory",
    "build_mesa_hybrid_registration",
    "build_mesa_hybrid_scheduler_registry",
]
