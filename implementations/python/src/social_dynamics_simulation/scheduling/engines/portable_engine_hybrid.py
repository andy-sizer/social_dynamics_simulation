"""Versioned portable continuation state for engine-level hybrid scheduling."""

# ruff: noqa: I001

from __future__ import annotations

import heapq
import json
from collections.abc import Callable, Mapping
from typing import Any

from social_dynamics_simulation.scheduling.callback_registry import (
    CallbackBinding,
    CallbackRegistry,
)
from social_dynamics_simulation.scheduling.contracts import (
    PORTABLE_EVENT_REF_SCHEMA_VERSION,
    PortableEventRef,
)
from .engine_hybrid import EngineHybrid, EventHandle, _Event


class PortableEngineHybrid(EngineHybrid):
    """EngineHybrid with registered events and versioned process-owned state."""

    STATE_SCHEMA_VERSION = "engine-hybrid-continuation-v2"
    LEGACY_STATE_SCHEMA_VERSION = "engine-hybrid-continuation-v1"

    def __init__(
        self, *, integration_step: int = 1, callback_registry: CallbackRegistry
    ) -> None:
        if not isinstance(callback_registry, CallbackRegistry):
            raise TypeError("callback_registry must be a CallbackRegistry")
        super().__init__(integration_step=integration_step)
        self._callback_registry = callback_registry
        self._portable_bindings: dict[int, CallbackBinding] = {}
        self._portable_ref_event_ids: set[int] = set()
        self._run_id: str | None = None

    def bind_run_identity(self, run_id: str) -> None:
        """Bind portable event references to the logical run identity."""
        if not isinstance(run_id, str) or not run_id.strip():
            raise ValueError("run_id must be a non-empty string")
        if self._run_id is not None and self._run_id != run_id:
            raise RuntimeError("portable engine is already bound to another run")
        self._run_id = run_id

    def _require_run_id(self) -> str:
        if self._run_id is None:
            raise RuntimeError("portable event API requires a bound run identity")
        return self._run_id

    def schedule_portable_at(
        self,
        time: int,
        callback_id: str,
        payload: Mapping[str, Any] | None = None,
        *,
        priority: int = 0,
    ) -> PortableEventRef:
        """Schedule a registered callback that receives a PortableEventRef."""
        run_id = self._require_run_id()
        binding = self._callback_registry.bind(callback_id, payload)
        callback = self._callback_registry.resolve(binding)
        event_ref: PortableEventRef | None = None

        def invoke(_native_handle: EventHandle, event_time: int) -> None:
            if event_ref is None:
                raise RuntimeError("portable event reference was not initialised")
            callback(event_ref, event_time)

        handle = super().schedule_at(time, invoke, priority=priority)
        event_ref = PortableEventRef(run_id, handle.event_id)
        self._portable_bindings[handle.event_id] = binding
        self._portable_ref_event_ids.add(handle.event_id)
        return event_ref

    def cancel_portable(self, event_ref: PortableEventRef) -> bool:
        """Cancel a portable event reference in the active engine segment."""
        self._validate_portable_ref(event_ref)
        return self.cancel(EventHandle(event_ref.event_id, self._owner_token))

    def reschedule_portable(
        self,
        event_ref: PortableEventRef,
        time: int,
        *,
        priority: int | None = None,
    ) -> None:
        """Reschedule a portable reference without exposing an engine handle."""
        self._validate_portable_ref(event_ref)
        self.reschedule(
            EventHandle(event_ref.event_id, self._owner_token),
            time,
            priority=priority,
        )

    def _validate_portable_ref(self, event_ref: PortableEventRef) -> None:
        if not isinstance(event_ref, PortableEventRef):
            raise TypeError("event_ref must be a PortableEventRef")
        if event_ref.run_id != self._require_run_id():
            raise ValueError("portable event reference belongs to another run")
        if event_ref.event_id not in self._portable_ref_event_ids:
            raise ValueError(
                "portable event reference does not identify a portable event"
            )

    def schedule_at(
        self,
        time: int,
        callback: Callable[[EventHandle, int], None],
        *,
        priority: int = 0,
    ) -> EventHandle:
        raise TypeError("portable engine scheduling requires schedule_registered_at()")

    def schedule_registered_at(
        self,
        time: int,
        callback_id: str,
        payload: Mapping[str, Any] | None = None,
        *,
        priority: int = 0,
    ) -> EventHandle:
        binding = self._callback_registry.bind(callback_id, payload)
        callback = self._callback_registry.resolve(binding)
        handle = super().schedule_at(time, callback, priority=priority)
        self._portable_bindings[handle.event_id] = binding
        return handle

    def cancel(self, handle: EventHandle) -> bool:
        cancelled = super().cancel(handle)
        if cancelled:
            self._portable_bindings.pop(handle.event_id, None)
            self._portable_ref_event_ids.discard(handle.event_id)
        return cancelled

    @staticmethod
    def _portable_mapping(value: object, label: str) -> dict[str, Any]:
        if not isinstance(value, Mapping):
            raise ValueError(f"{label} must be a mapping")
        copied = dict(value)

        def validate(item: object, path: str = "$") -> None:
            if isinstance(item, dict):
                for key, child in item.items():
                    if not isinstance(key, str):
                        raise ValueError(f"{label} key at {path} must be a string")
                    validate(child, f"{path}.{key}")
            elif isinstance(item, (list, tuple)):
                for index, child in enumerate(item):
                    validate(child, f"{path}[{index}]")

        validate(copied)
        try:
            json.dumps(copied, sort_keys=True, separators=(",", ":"), allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{label} is not portable JSON: {exc}") from exc
        return copied

    def export_state(self) -> dict[str, object]:
        """Export process state, integration boundary, and pending events."""
        if self.failed:
            raise RuntimeError("cannot export a failed engine")
        if self._running or self._advancing_until is not None:
            raise RuntimeError("engine export requires a completed safe point")

        process_records: list[dict[str, object]] = []
        for order, (_, process) in enumerate(self._processes):
            schema_version = getattr(process, "state_schema_version", None)
            exporter = getattr(process, "export_state", None)
            importer = getattr(process, "import_state", None)
            if (
                not isinstance(schema_version, str)
                or not schema_version.strip()
                or not callable(exporter)
                or not callable(importer)
            ):
                raise RuntimeError(
                    f"process {process.name!r} lacks the portable "
                    "process-state protocol"
                )
            process_records.append(
                {
                    "process_id": order + 1,
                    "name": process.name,
                    "registration_order": order,
                    "state_schema_version": schema_version,
                    "state": self._portable_mapping(
                        exporter(), f"process {process.name!r} state"
                    ),
                }
            )

        event_records: list[dict[str, object]] = []
        for event_id, event in sorted(self._events.items()):
            binding = self._portable_bindings.get(event_id)
            if binding is None:
                raise RuntimeError(
                    f"event {event_id} was scheduled with a non-portable callback"
                )
            event_records.append(
                {
                    "event_id": event_id,
                    "time": event.time,
                    "priority": event.priority,
                    "sequence": event.sequence,
                    "generation": event.generation,
                    "callback": binding.to_record(),
                    "event_ref_protocol_version": (
                        PORTABLE_EVENT_REF_SCHEMA_VERSION
                        if event_id in self._portable_ref_event_ids
                        else None
                    ),
                }
            )

        return {
            "schema_version": self.STATE_SCHEMA_VERSION,
            "now": self._now,
            "integration_step": self._integration_step,
            "next_integration_time": self._next_integration_time,
            "started": self._started,
            "next_event_id": self._next_event_id,
            "next_sequence": self._sequence,
            "processes": process_records,
            "events": event_records,
        }

    def import_state(self, state: Mapping[str, object]) -> None:
        """Validate records and factories before restoring process state and queue."""
        if self._running or self._advancing_until is not None or self.failed:
            raise RuntimeError("engine state import requires a healthy safe point")
        if not isinstance(state, Mapping):
            raise ValueError("engine scheduler state must be a mapping")
        required = {
            "schema_version",
            "now",
            "integration_step",
            "next_integration_time",
            "started",
            "next_event_id",
            "next_sequence",
            "processes",
            "events",
        }
        if set(state) != required or state["schema_version"] not in {
            self.STATE_SCHEMA_VERSION,
            self.LEGACY_STATE_SCHEMA_VERSION,
        }:
            raise ValueError("engine scheduler state schema or fields are invalid")

        def integer(value: object, label: str, *, minimum: int = 0) -> int:
            if type(value) is not int or value < minimum:
                raise ValueError(f"{label} must be an integer >= {minimum}")
            return value

        now = integer(state["now"], "now")
        integration_step = integer(
            state["integration_step"], "integration_step", minimum=1
        )
        if integration_step != self._integration_step:
            raise ValueError(
                "checkpoint integration_step does not match configured integration_step"
            )
        next_integration_time = integer(
            state["next_integration_time"], "next_integration_time", minimum=1
        )
        started = state["started"]
        if type(started) is not bool:
            raise ValueError("started must be a boolean")
        if self._processes and (
            next_integration_time <= now
            or next_integration_time % integration_step != 0
        ):
            raise ValueError("next integration boundary is invalid")
        next_event_id = integer(state["next_event_id"], "next_event_id", minimum=1)
        next_sequence = integer(state["next_sequence"], "next_sequence")
        raw_processes = state["processes"]
        raw_events = state["events"]
        if not isinstance(raw_processes, list) or not isinstance(raw_events, list):
            raise ValueError("processes and events must be lists")
        if len(raw_processes) != len(self._processes):
            raise ValueError(
                "checkpoint process set does not match registered processes"
            )

        staged_processes: list[tuple[object, Mapping[str, object]]] = []
        for order, (raw, registered) in enumerate(zip(raw_processes, self._processes)):
            _, process = registered
            if not isinstance(raw, Mapping) or set(raw) != {
                "process_id",
                "name",
                "registration_order",
                "state_schema_version",
                "state",
            }:
                raise ValueError("process record fields are invalid")
            process_id = integer(raw["process_id"], "process_id", minimum=1)
            registration_order = integer(
                raw["registration_order"], "registration_order"
            )
            schema_version = getattr(process, "state_schema_version", None)
            importer = getattr(process, "import_state", None)
            if (
                process_id != order + 1
                or raw["name"] != process.name
                or registration_order != order
                or not isinstance(schema_version, str)
                or raw["state_schema_version"] != schema_version
                or not callable(importer)
            ):
                raise ValueError(
                    "checkpoint process identity/order/schema does not match"
                )
            staged_processes.append(
                (
                    process,
                    self._portable_mapping(
                        raw["state"], f"process {process.name!r} state"
                    ),
                )
            )

        staged_events: dict[int, _Event] = {}
        staged_bindings: dict[int, CallbackBinding] = {}
        queue_records: list[tuple[int, int, int, int, int]] = []
        seen_sequences: set[int] = set()
        max_event_id = 0
        max_sequence = -1
        for raw in raw_events:
            if not isinstance(raw, Mapping) or set(raw) not in (
                {
                    "event_id",
                    "time",
                    "priority",
                    "sequence",
                    "generation",
                    "callback",
                },
                {
                    "event_id",
                    "time",
                    "priority",
                    "sequence",
                    "generation",
                    "callback",
                    "event_ref_protocol_version",
                },
            ):
                raise ValueError("event record fields are invalid")
            event_id = integer(raw["event_id"], "event_id", minimum=1)
            time = integer(raw["time"], "event time")
            priority = raw["priority"]
            if type(priority) is not int:
                raise ValueError("event priority must be an integer")
            sequence = integer(raw["sequence"], "event sequence")
            generation = integer(raw["generation"], "event generation")
            if time < now or event_id in staged_events or sequence in seen_sequences:
                raise ValueError("pending event identity/time/sequence is invalid")
            callback_record = raw["callback"]
            if not isinstance(callback_record, Mapping):
                raise ValueError("event callback binding must be a mapping")
            binding = self._callback_registry.restore_binding(callback_record)
            callback = self._callback_registry.resolve(binding)
            ref_protocol = raw.get("event_ref_protocol_version")
            if ref_protocol is not None:
                if ref_protocol != PORTABLE_EVENT_REF_SCHEMA_VERSION:
                    raise ValueError("unsupported portable event reference protocol")
                event_ref = PortableEventRef(self._require_run_id(), event_id)
                portable_callback = callback

                def callback(_handle, event_time, fn=portable_callback, ref=event_ref):
                    fn(ref, event_time)

            staged_events[event_id] = _Event(
                time, priority, sequence, generation, callback
            )
            staged_bindings[event_id] = binding
            queue_records.append((time, priority, sequence, event_id, generation))
            seen_sequences.add(sequence)
            max_event_id = max(max_event_id, event_id)
            max_sequence = max(max_sequence, sequence)

        if next_event_id <= max_event_id or next_sequence <= max_sequence:
            raise ValueError("next identity counters must exceed all pending records")

        # All process state and callback factories are validated before mutation.
        for process, process_state in staged_processes:
            process.import_state(process_state)

        self._now = now
        self._next_integration_time = next_integration_time
        self._started = started
        self._next_event_id = next_event_id
        self._sequence = next_sequence
        self._events = staged_events
        self._portable_bindings = staged_bindings
        self._portable_ref_event_ids = {
            event_id
            for event_id, event in staged_events.items()
            if event_id in staged_bindings
            and any(
                raw.get("event_id") == event_id
                and raw.get("event_ref_protocol_version") is not None
                for raw in raw_events
            )
        }
        self._queue = queue_records
        heapq.heapify(self._queue)
