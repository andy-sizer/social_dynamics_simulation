"""Portable MASON event-queue state layered over the native scheduler.

Only registered callback IDs and JSON payloads cross the checkpoint boundary.
The native heap is reconstructed from validated logical event records.
"""

from __future__ import annotations

import heapq
from collections.abc import Callable, Mapping
from typing import Any

from callback_registry import CallbackBinding, CallbackRegistry
from event_scheduler import EventHandle, EventScheduler, _Event


class PortableMasonEventScheduler(EventScheduler):
    """EventScheduler that permits export only for registry-bound callbacks."""

    STATE_SCHEMA_VERSION = "mason-event-queue-v1"

    def __init__(self, callback_registry: CallbackRegistry) -> None:
        if not isinstance(callback_registry, CallbackRegistry):
            raise TypeError("callback_registry must be a CallbackRegistry")
        super().__init__()
        self._callback_registry = callback_registry
        self._portable_bindings: dict[int, CallbackBinding] = {}

    def schedule_at(
        self,
        time: int,
        callback: Callable[[EventHandle, int], None],
        *,
        priority: int = 0,
    ) -> EventHandle:
        raise TypeError(
            "portable MASON scheduling requires schedule_registered_at()"
        )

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
                }
            )
        return {
            "schema_version": self.STATE_SCHEMA_VERSION,
            "now": self._now,
            "next_event_id": self._next_event_id,
            "next_sequence": self._next_sequence,
            "events": events,
        }

    @classmethod
    def from_state(
        cls, state: Mapping[str, object], callback_registry: CallbackRegistry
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
        if (
            set(state) != required
            or state["schema_version"] != cls.STATE_SCHEMA_VERSION
        ):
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

        staged: list[tuple[int, _Event, CallbackBinding]] = []
        seen_ids: set[int] = set()
        seen_sequences: set[int] = set()
        max_id = 0
        max_sequence = -1
        for raw in raw_events:
            if not isinstance(raw, Mapping) or set(raw) != {
                "event_id",
                "time",
                "priority",
                "sequence",
                "generation",
                "interval",
                "callback",
            }:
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
            staged.append(
                (
                    event_id,
                    _Event(time, priority, sequence, generation, callback, interval),
                    binding,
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
        for event_id, event, binding in staged:
            scheduler._events[event_id] = event
            scheduler._portable_bindings[event_id] = binding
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
