"""Deterministic fixed-step scheduler prototype for the V3.0.2 study.

A global integer clock advances one tick at a time. Registered processes run
once per tick, ordered by stage and then registration order. This is scheduler
infrastructure, not a substantive social model.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Protocol

from social_dynamics_simulation.core.process_contracts import (
    SchedulerNeutralProcessContext,
)


def _require_string_object_keys(value: object, path: str = "$") -> None:
    """Reject mapping keys that JSON encoding would silently coerce."""
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str):
                raise ValueError(f"process state object key at {path} must be a string")
            _require_string_object_keys(child, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            _require_string_object_keys(child, f"{path}[{index}]")


StepContext = SchedulerNeutralProcessContext


class StepProcess(Protocol):
    """Minimal process interface for the fixed-step prototype."""

    name: str
    stage: int
    state_schema_version: str
    process_protocol_version: str

    def step(self, context: StepContext) -> None:
        """Execute this process for the supplied model interval."""

    def export_state(self) -> Mapping[str, object]:
        """Export process-owned continuation state as JSON-compatible data."""

    def import_state(self, state: Mapping[str, object]) -> None:
        """Restore process-owned continuation state from decoded data."""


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
    def completion_status(self) -> str:
        """Aggregate optional process lifecycle status without implying completion.

        Processes without an explicit completion_status remain active. This
        preserves the conservative legacy contract while allowing bounded
        event-pump processes to report quiescence accurately.
        """
        if not self._processes:
            return "quiescent"
        ordered = sorted(self._processes, key=lambda item: (item[0], item[1]))
        statuses = [
            getattr(process, "completion_status", "active") for _, _, process in ordered
        ]
        if any(
            status not in {"active", "quiescent", "completed"} for status in statuses
        ):
            return "active"
        if "active" in statuses:
            return "active"
        if all(status == "completed" for status in statuses):
            return "completed"
        return "quiescent"

    @property
    def failed(self) -> bool:
        """Whether a process failure has made this scheduler unusable."""
        return self._failed

    def export_state(self) -> dict[str, object]:
        """Export scheduler and process state at a completed safe point."""
        if self._running:
            raise RuntimeError("cannot export scheduler state while running")
        if self._failed:
            raise RuntimeError("cannot export a failed scheduler")
        ordered = sorted(self._processes, key=lambda item: (item[0], item[1]))
        processes = []
        for stage, order, process in ordered:
            exporter = getattr(process, "export_state", None)
            importer = getattr(process, "import_state", None)
            if not callable(exporter) or not callable(importer):
                raise RuntimeError(
                    f"process {process.name!r} lacks explicit state export/import"
                )
            schema_version = getattr(process, "state_schema_version", None)
            if not isinstance(schema_version, str) or not schema_version.strip():
                raise RuntimeError(
                    f"process {process.name!r} lacks a state schema version"
                )
            payload = exporter()
            if not isinstance(payload, Mapping):
                raise TypeError(
                    f"process {process.name!r} export_state() must return a mapping"
                )
            _require_string_object_keys(dict(payload))
            try:
                json.dumps(
                    dict(payload),
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                    allow_nan=False,
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"process {process.name!r} state is not JSON-compatible"
                ) from exc
            processes.append(
                {
                    "name": process.name,
                    "stage": stage,
                    "registration_order": order,
                    "state_schema_version": schema_version,
                    "process_protocol_version": getattr(
                        process, "process_protocol_version", None
                    ),
                    "state": dict(payload),
                }
            )
        return {
            "schema_version": "fixed-step-state-v2",
            "tick": self._tick,
            "started": self._started,
            "failed": self._failed,
            "processes": processes,
        }

    def import_state(self, state: object) -> None:
        """Restore scheduler and process state after fresh process registration."""
        if self._running or self._started or self._tick != 0:
            raise RuntimeError("scheduler state can only be imported before execution")
        if not isinstance(state, Mapping) or set(state) != {
            "schema_version",
            "tick",
            "started",
            "failed",
            "processes",
        }:
            raise ValueError("fixed-step state fields are invalid")
        state_schema = state["schema_version"]
        if state_schema not in {"fixed-step-state-v1", "fixed-step-state-v2"}:
            raise ValueError("unsupported fixed-step state schema")
        tick = state["tick"]
        if type(tick) is not int or tick < 0:
            raise ValueError("fixed-step state tick must be a non-negative integer")
        if state["started"] is not True or state["failed"] is not False:
            raise ValueError(
                "only a started, non-failed safe-point state can be restored"
            )
        raw_processes = state["processes"]
        if not isinstance(raw_processes, list):
            raise ValueError("fixed-step process state must be a list")
        ordered = sorted(self._processes, key=lambda item: (item[0], item[1]))
        if len(raw_processes) != len(ordered):
            raise ValueError("registered process set does not match checkpoint")
        imports = []
        for raw, (stage, order, process) in zip(raw_processes, ordered, strict=True):
            expected_fields = {
                "name",
                "stage",
                "registration_order",
                "state_schema_version",
                "state",
            }
            if state_schema == "fixed-step-state-v2":
                expected_fields.add("process_protocol_version")
            if not isinstance(raw, Mapping) or set(raw) != expected_fields:
                raise ValueError("fixed-step process state record is invalid")
            if (
                not isinstance(raw["name"], str)
                or type(raw["stage"]) is not int
                or type(raw["registration_order"]) is not int
                or not isinstance(raw["state_schema_version"], str)
                or raw["name"] != process.name
                or raw["stage"] != stage
                or raw["registration_order"] != order
                or raw["state_schema_version"]
                != getattr(process, "state_schema_version", None)
                or (
                    state_schema == "fixed-step-state-v2"
                    and raw["process_protocol_version"]
                    != getattr(process, "process_protocol_version", None)
                )
            ):
                raise ValueError(
                    "registered process identity/order does not match checkpoint"
                )
            payload = raw["state"]
            importer = getattr(process, "import_state", None)
            exporter = getattr(process, "export_state", None)
            if (
                not callable(importer)
                or not callable(exporter)
                or not isinstance(getattr(process, "state_schema_version", None), str)
                or not process.state_schema_version.strip()
            ):
                raise ValueError(
                    f"process {process.name!r} lacks explicit state export/import"
                )
            if not isinstance(payload, Mapping):
                raise ValueError(f"process {process.name!r} state must be a mapping")
            _require_string_object_keys(dict(payload))
            try:
                json.dumps(
                    dict(payload),
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                    allow_nan=False,
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"process {process.name!r} state is not JSON-compatible"
                ) from exc
            imports.append((importer, dict(payload)))
        for importer, payload in imports:
            importer(payload)
        self._tick = tick
        self._started = True
        self._failed = False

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
