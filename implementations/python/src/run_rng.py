"""Compatibility facade for the canonical V3 run-owned random streams."""

# ruff: noqa: I001

from social_dynamics_simulation.core.randomness import (
    ALGORITHM_ID,
    ALGORITHM_VERSION,
    DERIVATION_SCHEMA_VERSION,
    RNGCounterExhausted,
    RNGDescriptor,
    RNGError,
    RNGSnapshot,
    RNGStreamSnapshot,
    RandomStream,
    RunRandomStreams,
    SNAPSHOT_SCHEMA_VERSION,
    philox4x64_10,
)

__all__ = [
    "ALGORITHM_ID",
    "ALGORITHM_VERSION",
    "DERIVATION_SCHEMA_VERSION",
    "RNGCounterExhausted",
    "RNGDescriptor",
    "RNGError",
    "RNGSnapshot",
    "RNGStreamSnapshot",
    "RandomStream",
    "RunRandomStreams",
    "SNAPSHOT_SCHEMA_VERSION",
    "philox4x64_10",
]
