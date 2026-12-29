"""Compatibility facade for canonical scheduler transfer contracts."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.transfer import (
    SCHEDULER_IDS,
    TRANSFER_SCHEMA_VERSION,
    SchedulerTransferEnvelope,
    SchedulerTransferError,
    SchedulerTransferProfile,
    SchedulerTransferProfileRegistry,
    initial_switch_matrix,
)

__all__ = [
    "SCHEDULER_IDS",
    "TRANSFER_SCHEMA_VERSION",
    "SchedulerTransferEnvelope",
    "SchedulerTransferError",
    "SchedulerTransferProfile",
    "SchedulerTransferProfileRegistry",
    "initial_switch_matrix",
]
