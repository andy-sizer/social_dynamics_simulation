"""Scheduler-neutral public contracts for portable V3 scheduler switching."""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from social_dynamics_simulation.core.process_contracts import (
    SchedulerNeutralProcessContext as SchedulerNeutralProcessContext,
    SchedulerNeutralRecurringProcess as SchedulerNeutralRecurringProcess,
)


PORTABLE_EVENT_REF_SCHEMA_VERSION = "sds-portable-event-ref-v1"
RECURRING_PROCESS_PROTOCOL_VERSION = "sds-recurring-process-v1"

__all__ = [
    "PORTABLE_EVENT_REF_SCHEMA_VERSION",
    "RECURRING_PROCESS_PROTOCOL_VERSION",
    "PortableEventRef",
    "SchedulerNeutralProcessContext",
    "SchedulerNeutralRecurringProcess",
]


@dataclass(frozen=True, slots=True)
class PortableEventRef:
    """Stable event identity that survives replacement of its owning scheduler.

    The reference deliberately contains no adapter identity or native handle.
    A scheduler resolves it only while serving the same logical run.
    """

    run_id: str
    event_id: int
    schema_version: str = PORTABLE_EVENT_REF_SCHEMA_VERSION

    def __post_init__(self) -> None:
        if not isinstance(self.run_id, str) or not self.run_id.strip():
            raise ValueError("run_id must be a non-empty string")
        if type(self.event_id) is not int or self.event_id < 1:
            raise ValueError("event_id must be a positive integer")
        if self.schema_version != PORTABLE_EVENT_REF_SCHEMA_VERSION:
            raise ValueError("unsupported portable event reference schema")

    def to_record(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "run_id": self.run_id,
            "event_id": self.event_id,
        }

    @classmethod
    def from_record(cls, value: Mapping[str, object]) -> "PortableEventRef":
        if not isinstance(value, Mapping) or set(value) != {
            "schema_version",
            "run_id",
            "event_id",
        }:
            raise ValueError("portable event reference record fields are invalid")
        return cls(
            run_id=value["run_id"],
            event_id=value["event_id"],
            schema_version=value["schema_version"],
        )
