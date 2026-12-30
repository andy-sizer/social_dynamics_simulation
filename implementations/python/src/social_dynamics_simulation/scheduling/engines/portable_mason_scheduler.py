"""Portable MASON event-queue state layered over the native scheduler.

Only registered callback IDs and JSON payloads cross the checkpoint boundary.
The native heap is reconstructed from validated logical event records.
"""

# ruff: noqa: I001

from __future__ import annotations

import heapq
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
from .event_scheduler import EventHandle, EventScheduler, _Event


class PortableMasonEventScheduler(EventScheduler):
    """EventScheduler that permits export only for registry-bound callbacks."""

    STATE_SCHEMA_VERSION = "mason-event-queue-v2"
    LEGACY_STATE_SCHEMA_VERSION = "mason-event-queue-v1"

    def __init__(self, callback_registry: CallbackRegistry) -> None:
        if not isinstance(callback_registry, CallbackRegistry):
            raise TypeError("callback_registry must be a CallbackRegistry")
        super().__init__()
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

    def schedule_portable_every(
        self,
        interval: int,
        callback_id: str,
        payload: Mapping[str, Any] | None = None,
        *,
        start_time: int | None = None,
        priority: int = 0,
    ) -> PortableEventRef:
        """Schedule a recurring registered callback with a stable portable ref."""
        run_id = self._require_run_id()
        binding = self._callback_registry.bind(callback_id, payload)
        callback = self._callback_registry.resolve(binding)
        event_ref: PortableEventRef | None = None

        def invoke(_native_handle: EventHandle, event_time: int) -> None:
            if event_ref is None:
                raise RuntimeError("portable event reference was not initialised")
            callback(event_ref, event_time)

        handle = super().schedule_every(
            interval, invoke, start_time=start_time, priority=priority
        )
        event_ref = PortableEventRef(run_id, handle.event_id)
        self._portable_bindings[handle.event_id] = binding
        self._portable_ref_event_ids.add(handle.event_id)
        return event_ref

    def cancel_portable(self, event_ref: PortableEventRef) -> bool:
        """Cancel a portable event reference resolved by the active segment."""
        self._validate_portable_ref(event_ref)
        return self.cancel(EventHandle(event_ref.event_id, self._owner_token))

    def reschedule_portable(
        self,
        event_ref: PortableEventRef,
        time: int,
        *,
        priority: int | None = None,
    ) -> None:
        """Reschedule a portable event without exposing a native event handle."""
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
        raise TypeError("portable MASON scheduling requires schedule_registered_at()")

    def schedule_every(
        self,
        interval: int,
        callback: Callable[[EventHandle, int], None],
        *,
        start_time: int | None = None,
        priority: int = 0,
    ) -> EventHandle:
        raise TypeError(
            "portable MASON scheduling requires schedule_registered_every()"
        )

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

    def schedule_registered_every(
        self,
        interval: int,
        callback_id: str,
        payload: Mapping[str, Any] | None = None,
        *,
        start_time: int | None = None,
        priority: int = 0,
    ) -> EventHandle:
        binding = self._callback_registry.bind(callback_id, payload)
        callback = self._callback_registry.resolve(binding)
        handle = super().schedule_every(
            interval, callback, start_time=start_time, priority=priority
        )
        self._portable_bindings[handle.event_id] = binding
        return handle

    def cancel(self, handle: EventHandle) -> bool:
        cancelled = super().cancel(handle)
        if cancelled:
            self._portable_bindings.pop(handle.event_id, None)
            self._portable_ref_event_ids.discard(handle.event_id)
        return cancelled

    def export_state(self) -> dict[str, object]:
        if self.failed:
            raise RuntimeError("cannot export a failed event scheduler")
        if self._running:
            raise RuntimeError("event queue export requires a completed safe point")
        events: list[dict[str, object]] = []
        for event_id, event in sorted(self._events.items()):
            binding = self._portable_bindings.get(event_id)
            if binding is None:
                raise RuntimeError(
                    f"event {event_id} was scheduled with a non-portable callback"
                )
            events.append(
                {
                    "event_id": event_id,
                    "time": event.time,
                    "priority": event.priority,
                    "sequence": event.sequence,
                    "generation": event.generation,
                    "interval": event.interval,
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
            "next_event_id": self._next_event_id,
            "next_sequence": self._next_sequence,
            "events": events,
        }

    def import_state(self, state: Mapping[str, object]) -> None:
        """Replace queue state in place while preserving the public queue object.

        Callback factories may retain the queue API supplied during provider
        initialization. In-place replacement keeps those references live
        across checkpoint restore and scheduler transfer.
        """
        if self._running:
            raise RuntimeError("cannot import event queue state while running")
        restored = type(self).from_state(
            state, self._callback_registry, run_id=self._run_id
        )
        self.__dict__.clear()
        self.__dict__.update(restored.__dict__)

    @classmethod
    def from_state(
        cls,
        state: Mapping[str, object],
        callback_registry: CallbackRegistry,
        *,
        run_id: str | None = None,
    ) -> PortableMasonEventScheduler:
        """Validate and reconstruct a fresh scheduler without partial mutation."""
        if not isinstance(state, Mapping):
            raise ValueError("MASON scheduler state must be a mapping")
        required = {
            "schema_version",
            "now",
            "next_event_id",
            "next_sequence",
            "events",
        }
        if set(state) != required or state["schema_version"] not in {
            cls.STATE_SCHEMA_VERSION,
            cls.LEGACY_STATE_SCHEMA_VERSION,
        }:
            raise ValueError("MASON scheduler state schema or fields are invalid")

        def integer(value: object, label: str, *, minimum: int = 0) -> int:
            if type(value) is not int or value < minimum:
                raise ValueError(f"{label} must be an integer >= {minimum}")
            return value

        now = integer(state["now"], "now")
        next_event_id = integer(state["next_event_id"], "next_event_id", minimum=1)
        next_sequence = integer(state["next_sequence"], "next_sequence")
        raw_events = state["events"]
        if not isinstance(raw_events, list):
            raise ValueError("events must be a list")

        staged: list[tuple[int, _Event, CallbackBinding, bool]] = []
        seen_ids: set[int] = set()
        seen_sequences: set[int] = set()
        max_id = 0
        max_sequence = -1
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
                    "interval",
                    "callback",
                }
                and set(raw)
                != {
                    "event_id",
                    "time",
                    "priority",
                    "sequence",
                    "generation",
                    "interval",
                    "callback",
                    "event_ref_protocol_version",
                }
                and not (
                    state["schema_version"] == cls.STATE_SCHEMA_VERSION
                    and set(raw)
                    == {
                        "event_id",
                        "time",
                        "priority",
                        "sequence",
                        "generation",
                        "interval",
                        "callback",
                        "event_ref_protocol_version",
                    }
                )
            ):
                raise ValueError("event record fields are invalid")
            event_id = integer(raw["event_id"], "event_id", minimum=1)
            time = integer(raw["time"], "event time")
            priority = raw["priority"]
            if type(priority) is not int:
                raise ValueError("event priority must be an integer")
            sequence = integer(raw["sequence"], "sequence")
            generation = integer(raw["generation"], "generation")
            interval = raw["interval"]
            if interval is not None:
                interval = integer(interval, "interval", minimum=1)
            if time < now:
                raise ValueError("pending event time cannot precede scheduler time")
            if event_id in seen_ids or sequence in seen_sequences:
                raise ValueError("event IDs and insertion sequences must be unique")
            binding_record = raw["callback"]
            if not isinstance(binding_record, Mapping):
                raise ValueError("callback binding must be a mapping")
            binding = callback_registry.restore_binding(binding_record)
            callback = callback_registry.resolve(binding)
            ref_protocol = raw.get("event_ref_protocol_version")
            if ref_protocol is not None:
                if ref_protocol != PORTABLE_EVENT_REF_SCHEMA_VERSION or not run_id:
                    raise ValueError(
                        "portable event reference requires matching run identity"
                    )
                event_ref = PortableEventRef(run_id, event_id)
                portable_callback = callback

                def callback(_handle, event_time, fn=portable_callback, ref=event_ref):
                    fn(ref, event_time)

            staged.append(
                (
                    event_id,
                    _Event(time, priority, sequence, generation, callback, interval),
                    binding,
                    ref_protocol is not None,
                )
            )
            seen_ids.add(event_id)
            seen_sequences.add(sequence)
            max_id = max(max_id, event_id)
            max_sequence = max(max_sequence, sequence)

        if next_event_id <= max_id or next_sequence <= max_sequence:
            raise ValueError("next identity counters must exceed all pending records")

        scheduler = cls(callback_registry)
        scheduler._now = now
        scheduler._next_event_id = next_event_id
        scheduler._next_sequence = next_sequence
        if run_id is not None:
            scheduler.bind_run_identity(run_id)
        for event_id, event, binding, has_portable_ref in staged:
            scheduler._events[event_id] = event
            scheduler._portable_bindings[event_id] = binding
            if has_portable_ref:
                scheduler._portable_ref_event_ids.add(event_id)
            heapq.heappush(
                scheduler._queue,
                (
                    event.time,
                    event.priority,
                    event.sequence,
                    event_id,
                    event.generation,
                ),
            )
        return scheduler
