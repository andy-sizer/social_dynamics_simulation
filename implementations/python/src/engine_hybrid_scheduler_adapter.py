"""Compatibility facade for the canonical scheduler adapter."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter import (
    EngineHybridSchedulerBackend,
    build_engine_hybrid_registration,
    build_engine_hybrid_scheduler_registry,
)

__all__ = [
    "EngineHybridSchedulerBackend",
    "build_engine_hybrid_registration",
    "build_engine_hybrid_scheduler_registry",
]
