"""Compatibility facade for canonical V3 application model-history integration."""

# ruff: noqa: I001

from social_dynamics_simulation.application.model_history import (
    V3ModelHistoryProducers,
    V3ModelProviderState,
    bind_v3_model_history_producers,
    history_aware_v3_provider,
    prepare_v3_model_provider_context,
)

__all__ = [
    "V3ModelHistoryProducers",
    "V3ModelProviderState",
    "bind_v3_model_history_producers",
    "history_aware_v3_provider",
    "prepare_v3_model_provider_context",
]
