"""Canonical checkpoint persistence owner and legacy facade tests."""

# ruff: noqa: I001

from checkpointing import (
    AtomicCheckpointStore as LegacyAtomicCheckpointStore,
    CheckpointEnvelope as LegacyCheckpointEnvelope,
    CheckpointError as LegacyCheckpointError,
    StateCodec as LegacyStateCodec,
    StateCodecRegistry as LegacyStateCodecRegistry,
)
from social_dynamics_simulation.core.persistence import (
    AtomicCheckpointStore,
    CheckpointEnvelope,
    CheckpointError,
    StateCodec,
    StateCodecRegistry,
)


def test_legacy_checkpoint_module_reexports_canonical_objects():
    assert LegacyAtomicCheckpointStore is AtomicCheckpointStore
    assert LegacyCheckpointEnvelope is CheckpointEnvelope
    assert LegacyCheckpointError is CheckpointError
    assert LegacyStateCodec is StateCodec
    assert LegacyStateCodecRegistry is StateCodecRegistry
