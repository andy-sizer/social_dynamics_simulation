"""Versioned portable continuation state for Mesa-style hybrid ABM scheduling."""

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
from .hybrid_abm import EventHandle, HybridABM, _Event


class PortableHybridABM(HybridABM):
    """HybridABM with explicit process state and registered event callbacks."""

    STATE_SCHEMA_VERSION = "mesa-hybrid-continuation-v2"
    LEGACY_STATE_SCHEMA_VERSION = "mesa-hybrid-continuation-v1"

    def __init__(
        self, *, step_size: int = 1, callback_registry: CallbackRegistry
    ) -> None:
        if not isinstance(callback_registry, CallbackRegistry):
            raise TypeError("callback_registry must be a CallbackRegistry")
        super().__init__(step_size=step_size)
        self._callback_registry = callback_registry
        self._portable_bindings: dict[int, CallbackBinding] = {}

        self._run_id: str | None = None
        self._portable_ref_event_ids: set[int] = set()

    def bind_run_identity(self, run_id: str) -> None:
        """Bind portable references to the stable logical run identity."""
        if not isinstance(run_id, str) or not run_id.strip():
            raise ValueError("run_id must be a non-empty string")
        if self._run_id is not None and self._run_id != run_id:
            raise RuntimeError("portable scheduler is already bound to another run")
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
        """Schedule a registered callback that receives a portable event ref."""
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
        """Cancel a portable event reference resolved by the active segment."""
        self._validate_portable_ref(event_ref)
        return self.cancel(EventHandle(event_ref.event_id, self._owner_token))

    def reschedule_portable(
        self, event_ref: PortableEventRef, time: int, *, priority: int | None = None
    ) -> None:
        """Reschedule a portable event without exposing a native event handle."""
        self._validate_portable_ref(event_ref)
        self.reschedule(
            EventHandle(event_ref.event_id, self._owner_token), time, priority=priority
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
        raise TypeError("portable Mesa scheduling requires schedule_registered_at()")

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
        """Export process and event records at a completed safe point."""
        if self.failed:
            raise RuntimeError("cannot export a failed hybrid scheduler")
        if self._running:
            raise RuntimeError("hybrid export requires a completed safe point")

        process_queue: dict[int, tuple[int, int, int, int]] = {}
        for time, priority, sequence, kind, item_id, generation in self._queue:
            if kind == "process" and generation == self._process_steps.get(item_id):
                if item_id in process_queue:
                    raise RuntimeError("process has multiple active queue entries")
                process_queue[item_id] = (time, priority, sequence, generation)

        process_records: list[dict[str, object]] = []
        for order, (stage, process_id, process) in enumerate(self._processes):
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
            process_state = self._portable_mapping(
                exporter(), f"process {process.name!r} state"
            )
            activation = process_queue.get(process_id)
            if self._started and activation is None:
                raise RuntimeError(
                    f"started process {process.name!r} has no pending activation"
                )
            if not self._started and activation is not None:
                raise RuntimeError(
                    "unstarted scheduler has a pending process activation"
                )
            next_activation = None
            if activation is not None:
                time, priority, sequence, generation = activation
                next_activation = {
                    "time": time,
                    "priority": priority,
                    "sequence": sequence,
                    "generation": generation,
                }
            process_records.append(
                {
                    "process_id": process_id,
                    "name": process.name,
                    "stage": stage,
                    "registration_order": order,
                    "step_index": self._process_steps[process_id],
                    "state_schema_version": schema_version,
                    "process_protocol_version": getattr(
                        process, "process_protocol_version", None
                    ),
                    "state": process_state,
                    "next_activation": next_activation,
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
            "step_size": self._step_size,
            "started": self._started,
            "next_event_id": self._next_event_id,
            "next_sequence": self._sequence,
            "processes": process_records,
            "events": event_records,
        }

    def import_state(self, state: Mapping[str, object]) -> None:
        """Validate all records, then restore process state and rebuild the heap."""
        if self._running or self.failed:
            raise RuntimeError("hybrid state import requires a healthy safe point")
        if not isinstance(state, Mapping):
            raise ValueError("hybrid scheduler state must be a mapping")
        required = {
            "schema_version",
            "now",
            "step_size",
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
            raise ValueError("hybrid scheduler state schema or fields are invalid")

        def integer(value: object, label: str, *, minimum: int = 0) -> int:
            if type(value) is not int or value < minimum:
                raise ValueError(f"{label} must be an integer >= {minimum}")
            return value

        now = integer(state["now"], "now")
        step_size = integer(state["step_size"], "step_size", minimum=1)
        if step_size != self._step_size:
            raise ValueError("checkpoint step_size does not match configured step_size")
        started = state["started"]
        if type(started) is not bool:
            raise ValueError("started must be a boolean")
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

        seen_sequences: set[int] = set()
        process_steps: dict[int, int] = {}
        staged_processes: list[tuple[object, Mapping[str, object]]] = []
        queue_records: list[tuple[int, int, int, str, int, int]] = []
        for order, (raw, registered) in enumerate(zip(raw_processes, self._processes)):
            stage, process_id, process = registered
            expected_process_fields = {
                "process_id",
                "name",
                "stage",
                "registration_order",
                "step_index",
                "state_schema_version",
                "state",
                "next_activation",
            }
            if state["schema_version"] == self.STATE_SCHEMA_VERSION:
                expected_process_fields.add("process_protocol_version")
            if not isinstance(raw, Mapping) or set(raw) != expected_process_fields:
                raise ValueError("process record fields are invalid")
            raw_process_id = integer(raw["process_id"], "process_id", minimum=1)
            raw_stage = raw["stage"]
            raw_order = integer(raw["registration_order"], "registration_order")
            if (
                raw_process_id != process_id
                or raw["name"] != process.name
                or type(raw_stage) is not int
                or raw_stage != stage
                or raw_order != order
            ):
                raise ValueError("checkpoint process identity/order does not match")
            schema_version = getattr(process, "state_schema_version", None)
            importer = getattr(process, "import_state", None)
            if (
                not isinstance(schema_version, str)
                or raw["state_schema_version"] != schema_version
                or (
                    state["schema_version"] == self.STATE_SCHEMA_VERSION
                    and raw["process_protocol_version"]
                    != getattr(process, "process_protocol_version", None)
                )
                or not callable(importer)
            ):
                raise ValueError(
                    f"process {process.name!r} state schema or importer does not match"
                )
            step_index = integer(raw["step_index"], "process step_index")
            process_state = self._portable_mapping(
                raw["state"], f"process {process.name!r} state"
            )
            activation = raw["next_activation"]
            if started and activation is None:
                raise ValueError("started process is missing its next activation")
            if not started and activation is not None:
                raise ValueError("unstarted process cannot have a next activation")
            if activation is not None:
                if not isinstance(activation, Mapping) or set(activation) != {
                    "time",
                    "priority",
                    "sequence",
                    "generation",
                }:
                    raise ValueError("process activation record fields are invalid")
                time = integer(activation["time"], "process activation time")
                priority = activation["priority"]
                if type(priority) is not int or priority != stage:
                    raise ValueError("process activation priority does not match stage")
                sequence = integer(activation["sequence"], "process sequence")
                generation = integer(activation["generation"], "process generation")
                if time < now or generation != step_index:
                    raise ValueError("process activation time/generation is invalid")
                if sequence in seen_sequences:
                    raise ValueError("pending queue sequences must be unique")
                seen_sequences.add(sequence)
                queue_records.append(
                    (time, priority, sequence, "process", process_id, generation)
                )
            process_steps[process_id] = step_index
            staged_processes.append((process, process_state))

        staged_events: dict[int, _Event] = {}
        staged_bindings: dict[int, CallbackBinding] = {}
        max_event_id = 0
        max_sequence = max(seen_sequences, default=-1)
        for raw in raw_events:
            if (
                not isinstance(raw, Mapping)
                or set(raw)
                != {
                    "event_id",
                    "time",
                    "priority",
                    "sequence",
                    "generation",
                    "callback",
                }
                and set(raw)
                != {
                    "event_id",
                    "time",
                    "priority",
                    "sequence",
                    "generation",
                    "callback",
                    "event_ref_protocol_version",
                }
            ):
                raise ValueError("event record fields are invalid")
            event_id = integer(raw["event_id"], "event_id", minimum=1)
            time = integer(raw["time"], "event time")
            priority = raw["priority"]
            if type(priority) is not int:
                raise ValueError("event priority must be an integer")
            sequence = integer(raw["sequence"], "event sequence")
            generation = integer(raw["generation"], "event generation")
            if time < now:
                raise ValueError("pending event time cannot precede scheduler time")
            if event_id in staged_events or sequence in seen_sequences:
                raise ValueError("event IDs and pending queue sequences must be unique")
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
            queue_records.append(
                (time, priority, sequence, "event", event_id, generation)
            )
            seen_sequences.add(sequence)
            max_event_id = max(max_event_id, event_id)
            max_sequence = max(max_sequence, sequence)

        if next_event_id <= max_event_id or next_sequence <= max_sequence:
            raise ValueError("next identity counters must exceed all pending records")

        # All process records and callback factories are validated before mutation.
        for process, process_state in staged_processes:
            process.import_state(process_state)

        self._now = now
        self._started = started
        self._next_event_id = next_event_id
        self._sequence = next_sequence
        self._process_steps = process_steps
        self._events = staged_events
        self._portable_bindings = staged_bindings
        self._portable_ref_event_ids = {
            event_id
            for event_id, raw in (
                (item["event_id"], item)
                for item in raw_events
                if isinstance(item, Mapping)
            )
            if raw.get("event_ref_protocol_version") is not None
        }
        self._queue = queue_records
        heapq.heapify(self._queue)
