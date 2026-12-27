"""Scheduler-neutral public contracts for portable V3 scheduler switching."""

# ruff: noqa: I001
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol


PORTABLE_EVENT_REF_SCHEMA_VERSION = "sds-portable-event-ref-v1"
RECURRING_PROCESS_PROTOCOL_VERSION = "sds-recurring-process-v1"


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


@dataclass(frozen=True, slots=True, init=False)
class SchedulerNeutralProcessContext:
    """Canonical integer-tick context shared by fixed-step and Mesa adapters."""

    tick: int
    step_index: int

    def __init__(
        self,
        tick: int | None = None,
        step_index: int = 0,
        *,
        time: int | None = None,
    ) -> None:
        """Accept canonical tick and the legacy Mesa time keyword."""
        if tick is None:
            tick = time
        elif time is not None and time != tick:
            raise ValueError("tick and legacy time values must agree")
        if type(tick) is not int or tick < 0:
            raise ValueError("tick must be a non-negative integer")
        if type(step_index) is not int or step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        object.__setattr__(self, "tick", tick)
        object.__setattr__(self, "step_index", step_index)

    @property
    def time(self) -> int:
        """Compatibility alias for the former Mesa HybridContext.time field."""
        return self.tick


class SchedulerNeutralRecurringProcess(Protocol):
    """Public process contract for fixed-step and Mesa recurring execution."""

    name: str
    stage: int
    state_schema_version: str
    process_protocol_version: str

    def step(self, context: SchedulerNeutralProcessContext) -> None:
        """Execute one recurring activation at the canonical integer tick."""

    def export_state(self) -> Mapping[str, object]:
        """Return JSON-compatible process-owned continuation state."""

    def import_state(self, state: Mapping[str, object]) -> None:
        """Restore process-owned continuation state."""
