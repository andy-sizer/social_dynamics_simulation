"""Scheduler-neutral contracts for recurring model processes."""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol


RECURRING_PROCESS_PROTOCOL_VERSION = "sds-recurring-process-v1"


@dataclass(frozen=True, slots=True, init=False)
class SchedulerNeutralProcessContext:
    """Canonical integer-tick context shared by all scheduler adapters."""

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


__all__ = [
    "RECURRING_PROCESS_PROTOCOL_VERSION",
    "SchedulerNeutralProcessContext",
    "SchedulerNeutralRecurringProcess",
]
