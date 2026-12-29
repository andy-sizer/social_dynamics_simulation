"""Compatibility facade for canonical core checkpoint persistence."""

# ruff: noqa: I001

from social_dynamics_simulation.core.persistence.checkpointing import (
    CHECKPOINT_SCHEMA_VERSION,
    LEGACY_CHECKPOINT_SCHEMA_VERSION,
    AtomicCheckpointStore,
    CheckpointEnvelope,
    CheckpointError,
    StateCodec,
    StateCodecRegistry,
)

__all__ = [
    "CHECKPOINT_SCHEMA_VERSION",
    "LEGACY_CHECKPOINT_SCHEMA_VERSION",
    "AtomicCheckpointStore",
    "CheckpointEnvelope",
    "CheckpointError",
    "StateCodec",
    "StateCodecRegistry",
]
