"""Canonical checkpoint and state-codec persistence contracts."""

from .checkpointing import (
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
