"""Deterministic fixed-step scheduler prototype for the V3.0.2 study.

A global integer clock advances one tick at a time. Registered processes run
once per tick, ordered by stage and then registration order. This is scheduler
infrastructure, not a substantive social model.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class StepContext:
    """Temporal context supplied for one model interval."""

    tick: int
    step_index: int


class StepProcess(Protocol):
    """Minimal process interface for the fixed-step prototype."""

    name: str
    stage: int

    def step(self, context: StepContext) -> None:
        """Execute this process for the supplied model interval."""


class FixedStepABM:
    """Deterministic global fixed-step scheduler.

    A process called at tick t represents activity during [t, t + 1).
    Processes are ordered by integer stage, then registration order.
    Registration closes when the first run call begins. If a process raises,
    the scheduler enters a failed state because the tick may be partly
    executed and replay could duplicate side effects.
    """

    def __init__(self) -> None:
        self._processes: list[tuple[int, int, StepProcess]] = []
        self._names: set[str] = set()
        self._tick = 0
        self._started = False
        self._running = False
        self._failed = False

    @property
    def tick(self) -> int:
        """Return the next tick to execute."""
        return self._tick

    @property
    def process_names(self) -> tuple[str, ...]:
        """Return process names in execution order."""
        ordered = sorted(self._processes, key=lambda item: (item[0], item[1]))
        return tuple(item[2].name for item in ordered)

    @property
    def failed(self) -> bool:
        """Whether a process failure has made this scheduler unusable."""
        return self._failed

    def register(self, process: StepProcess) -> None:
        """Register a process before execution begins."""
        if self._started:
            raise RuntimeError("process registration is closed after run begins")
        name = getattr(process, "name", None)
        stage = getattr(process, "stage", None)
        callback = getattr(process, "step", None)
        if not isinstance(name, str) or not name.strip():
            raise ValueError("process name must be a non-empty string")
        if isinstance(stage, bool) or not isinstance(stage, int):
            raise ValueError("process stage must be an integer")
        if not callable(callback):
            raise ValueError("process must provide a callable step(context)")
        if name in self._names:
            raise ValueError(f"duplicate process name: {name}")
        self._names.add(name)
        self._processes.append((stage, len(self._processes), process))

    def export_checkpoint_state(self) -> dict[str, object]:
        """Export scheduler and registered process continuation state.

        Each process must implement the explicit checkpoint process protocol.
        Process-local state is never inferred from object attributes or reprs.
        """
        if self._running or self._failed:
            raise RuntimeError("cannot checkpoint a running or failed scheduler")
        process_records = []
        for stage, registration_order, process in self._processes:
            process_id = getattr(process, "checkpoint_process_id", None)
            schema_version = getattr(
                process, "checkpoint_state_schema_version", None
            )
            export_state = getattr(process, "export_checkpoint_state", None)
            if (
                not isinstance(process_id, str)
                or not process_id
                or not isinstance(schema_version, str)
                or not schema_version
                or not callable(export_state)
            ):
                raise NotImplementedError(
                    (
                        f"process {process.name!r} does not implement the "
                        "checkpoint process protocol"
                    )
                )
            state = export_state()
            if not isinstance(state, Mapping):
                raise RuntimeError(
                    f"process {process.name!r} checkpoint state must be a JSON object"
                )
            process_records.append(
                {
                    "name": process.name,
                    "stage": stage,
                    "registration_order": registration_order,
                    "process_id": process_id,
                    "state_schema_version": schema_version,
                    "state": dict(state),
                }
            )
        return {
            "schema_version": "fixed-step-state-v1",
            "tick": self._tick,
            "started": self._started,
            "processes": process_records,
        }

    def restore_checkpoint_state(self, payload: object) -> None:
        """Restore scheduler counters and explicit process states without stepping."""
        if self._running or self._started or self._failed:
            raise RuntimeError(
                "checkpoint state can only be restored into a fresh scheduler"
            )
        if not isinstance(payload, dict) or set(payload) != {
            "schema_version",
            "tick",
            "started",
            "processes",
        }:
            raise ValueError("fixed-step checkpoint fields are invalid")
        tick = payload["tick"]
        if type(tick) is not int or tick < 0:
            raise ValueError("fixed-step checkpoint tick must be non-negative")
        if payload["schema_version"] != "fixed-step-state-v1":
            raise ValueError("unsupported fixed-step checkpoint state schema")
        if type(payload["started"]) is not bool or not payload["started"]:
            raise ValueError("fixed-step checkpoint must represent a started scheduler")
        records = payload["processes"]
        if not isinstance(records, list) or len(records) != len(self._processes):
            raise ValueError(
                "fixed-step checkpoint process set does not match registration"
            )
        for expected, record in zip(self._processes, records, strict=True):
            stage, registration_order, process = expected
            if not isinstance(record, dict) or set(record) != {
                "name",
                "stage",
                "registration_order",
                "process_id",
                "state_schema_version",
                "state",
            }:
                raise ValueError("fixed-step process checkpoint fields are invalid")
            if (
                not isinstance(record["name"], str)
                or type(record["stage"]) is not int
                or type(record["registration_order"]) is not int
                or record["name"] != process.name
                or record["stage"] != stage
                or record["registration_order"] != registration_order
            ):
                raise ValueError("fixed-step process registration identity mismatch")
            if (
                record["process_id"]
                != getattr(process, "checkpoint_process_id", None)
                or record["state_schema_version"]
                != getattr(process, "checkpoint_state_schema_version", None)
            ):
                raise ValueError("fixed-step process identity or schema mismatch")
            restore_state = getattr(process, "restore_checkpoint_state", None)
            if not callable(restore_state) or not isinstance(record["state"], dict):
                raise NotImplementedError(
                    "fixed-step process does not implement checkpoint state restoration"
                )
            restore_state(record["state"])
        self._tick = tick
        self._started = True

    def run(self, steps: int) -> None:
        """Execute steps global ticks, preserving state between calls."""
        if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
            raise ValueError("steps must be a non-negative integer")
        if self._running:
            raise RuntimeError("scheduler execution is not re-entrant")
        if self._failed:
            raise RuntimeError("scheduler cannot continue after a process failure")
        self._started = True
        self._running = True
        ordered = sorted(self._processes, key=lambda item: (item[0], item[1]))
        try:
            for _ in range(steps):
                context = StepContext(tick=self._tick, step_index=self._tick)
                for _, _, process in ordered:
                    process.step(context)
                self._tick += 1
        except Exception:
            self._failed = True
            raise
        finally:
            self._running = False
