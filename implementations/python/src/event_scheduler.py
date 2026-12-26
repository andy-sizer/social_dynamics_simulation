"""Deterministic priority-queue event scheduler for V3.0.2 Prototype 2.

The scheduler advances model time to the next due event. Equal-time events
are ordered by integer priority (lower values first), then insertion sequence.
"""

from __future__ import annotations

import heapq
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import TypeAlias

Time: TypeAlias = int
EventCallback: TypeAlias = Callable[["EventHandle", Time], None]


@dataclass(frozen=True, slots=True)
class EventHandle:
    """Opaque stable identity for an event owned by one scheduler."""

    event_id: int
    _owner: object = field(repr=False, compare=False)


@dataclass(frozen=True, slots=True)
class _Event:
    time: Time
    priority: int
    sequence: int
    generation: int
    callback: EventCallback
    interval: Time | None


class EventScheduler:
    """MASON-style discrete-event scheduler with deterministic tie-breaking.

    run_until(t) executes all events due at or before t, then advances the
    clock to t. Recurring events use fixed-rate scheduling from their prior
    scheduled time. Cancellation is lazy in the heap. Callback failure is
    fail-stop because side effects cannot safely be replayed.
    """

    def __init__(self) -> None:
        self._owner_token = object()
        self._owner = object()
        self._now: Time = 0
        self._queue: list[tuple[Time, int, int, int, int]] = []
        self._events: dict[int, _Event] = {}
        self._next_event_id = 1
        self._next_sequence = 0
        self._running = False
        self._failed = False

    @property
    def now(self) -> Time:
        return self._now

    @property
    def failed(self) -> bool:
        return self._failed

    @property
    def pending_count(self) -> int:
        return len(self._events)

    def schedule_at(
        self,
        time: Time,
        callback: EventCallback,
        *,
        priority: int = 0,
    ) -> EventHandle:
        self._validate_time(time, "event time")
        self._validate_priority(priority)
        self._validate_callback(callback)
        if time < self._now:
            raise ValueError("event time cannot be earlier than current time")
        handle = EventHandle(self._next_event_id, self._owner_token)
        self._next_event_id += 1
        self._insert(handle.event_id, time, priority, callback, None, 0)
        return handle

    def schedule_every(
        self,
        interval: Time,
        callback: EventCallback,
        *,
        start_time: Time | None = None,
        priority: int = 0,
    ) -> EventHandle:
        self._validate_time(interval, "interval")
        if interval <= 0:
            raise ValueError("recurring interval must be greater than zero")
        self._validate_callback(callback)
        self._validate_priority(priority)
        first_time = self._now + interval if start_time is None else start_time
        self._validate_time(first_time, "start time")
        if first_time < self._now:
            raise ValueError("start time cannot be earlier than current time")
        handle = EventHandle(self._next_event_id, self._owner_token)
        self._next_event_id += 1
        self._insert(handle.event_id, first_time, priority, callback, interval, 0)
        return handle

    def cancel(self, handle: EventHandle) -> bool:
        self._validate_handle(handle)
        return self._events.pop(handle.event_id, None) is not None

    def reschedule(
        self,
        handle: EventHandle,
        time: Time,
        *,
        priority: int | None = None,
    ) -> None:
        self._validate_handle(handle)
        self._validate_time(time, "event time")
        if time < self._now:
            raise ValueError("event time cannot be earlier than current time")
        current = self._events.get(handle.event_id)
        if current is None:
            raise KeyError("event handle is not active")
        new_priority = current.priority if priority is None else priority
        self._validate_priority(new_priority)
        self._insert(
            handle.event_id,
            time,
            new_priority,
            current.callback,
            current.interval,
            current.generation + 1,
        )

    def export_checkpoint_state(self) -> dict[str, object]:
        """Export pending events and callback state using explicit callback codecs."""
        if self._running or self._failed:
            raise RuntimeError("cannot checkpoint a running or failed event scheduler")
        callback_ids: dict[int, int] = {}
        callback_records: list[dict[str, object]] = []
        event_records = []
        for event_id, event in sorted(self._events.items()):
            callback_key = id(event.callback)
            callback_instance_id = callback_ids.get(callback_key)
            if callback_instance_id is None:
                callback_id = getattr(event.callback, "checkpoint_callback_id", None)
                schema_version = getattr(
                    event.callback, "checkpoint_state_schema_version", None
                )
                export_state = getattr(event.callback, "export_checkpoint_state", None)
                if (
                    not isinstance(callback_id, str)
                    or not callback_id
                    or not isinstance(schema_version, str)
                    or not schema_version
                    or not callable(export_state)
                ):
                    raise NotImplementedError(
                        "pending event callback does not implement the checkpoint callback protocol"
                    )
                state = export_state()
                if not isinstance(state, Mapping):
                    raise RuntimeError(
                        "event callback checkpoint state must be a JSON object"
                    )
                callback_instance_id = len(callback_records)
                callback_ids[callback_key] = callback_instance_id
                callback_records.append(
                    {
                        "instance_id": callback_instance_id,
                        "callback_id": callback_id,
                        "state_schema_version": schema_version,
                        "state": dict(state),
                    }
                )
            event_records.append(
                {
                    "event_id": event_id,
                    "time": event.time,
                    "priority": event.priority,
                    "sequence": event.sequence,
                    "generation": event.generation,
                    "interval": event.interval,
                    "callback_instance_id": callback_instance_id,
                }
            )
        return {
            "schema_version": "mason-event-state-v1",
            "now": self._now,
            "next_event_id": self._next_event_id,
            "next_sequence": self._next_sequence,
            "callbacks": callback_records,
            "events": event_records,
        }

    def restore_checkpoint_state(
        self,
        payload: object,
        callback_resolver: Callable[[str, str, Mapping[str, object]], EventCallback],
    ) -> None:
        """Restore event queue and callback instances without executing callbacks."""
        if self._running or self._failed or self._events or self._queue or self._now:
            raise RuntimeError("event checkpoint restore requires a fresh scheduler")
        if not callable(callback_resolver):
            raise TypeError("callback_resolver must be callable")
        if not isinstance(payload, dict) or set(payload) != {
            "schema_version",
            "now",
            "next_event_id",
            "next_sequence",
            "callbacks",
            "events",
        }:
            raise ValueError("MASON event checkpoint fields are invalid")
        if payload["schema_version"] != "mason-event-state-v1":
            raise ValueError("unsupported MASON event checkpoint schema")
        now = payload["now"]
        next_event_id = payload["next_event_id"]
        next_sequence = payload["next_sequence"]
        if type(now) is not int or now < 0:
            raise ValueError("MASON checkpoint time must be non-negative")
        if type(next_event_id) is not int or next_event_id < 1:
            raise ValueError("MASON next_event_id must be a positive integer")
        if type(next_sequence) is not int or next_sequence < 0:
            raise ValueError("MASON next_sequence must be non-negative")
        callback_records = payload["callbacks"]
        event_records = payload["events"]
        if not isinstance(callback_records, list) or not isinstance(
            event_records, list
        ):
            raise ValueError("MASON callbacks and events must be lists")
        callbacks: dict[int, EventCallback] = {}
        callback_object_ids: set[int] = set()
        for expected_id, record in enumerate(callback_records):
            if not isinstance(record, dict) or set(record) != {
                "instance_id",
                "callback_id",
                "state_schema_version",
                "state",
            }:
                raise ValueError("MASON callback checkpoint fields are invalid")
            if (
                type(record["instance_id"]) is not int
                or record["instance_id"] != expected_id
            ):
                raise ValueError("MASON callback instance IDs must be canonical")
            callback_id = record["callback_id"]
            schema_version = record["state_schema_version"]
            state = record["state"]
            if (
                not isinstance(callback_id, str)
                or not callback_id
                or not isinstance(schema_version, str)
                or not schema_version
                or not isinstance(state, dict)
            ):
                raise ValueError("MASON callback identity or state is invalid")
            callback = callback_resolver(callback_id, schema_version, state)
            if not callable(callback):
                raise ValueError("MASON callback resolver must return a callable")
            if (
                getattr(callback, "checkpoint_callback_id", None) != callback_id
                or getattr(callback, "checkpoint_state_schema_version", None)
                != schema_version
            ):
                raise ValueError(
                    "MASON callback resolver returned an incompatible callback"
                )
            if id(callback) in callback_object_ids:
                raise ValueError(
                    "MASON callback resolver reused an object for distinct callback instances"
                )
            callback_object_ids.add(id(callback))
            callbacks[expected_id] = callback
        restored_events: dict[int, _Event] = {}
        restored_queue = []
        seen_sequences: set[int] = set()
        for record in event_records:
            if not isinstance(record, dict) or set(record) != {
                "event_id",
                "time",
                "priority",
                "sequence",
                "generation",
                "interval",
                "callback_instance_id",
            }:
                raise ValueError("MASON event checkpoint fields are invalid")
            event_id = record["event_id"]
            time = record["time"]
            priority = record["priority"]
            sequence = record["sequence"]
            generation = record["generation"]
            interval = record["interval"]
            callback_instance_id = record["callback_instance_id"]
            if (
                type(event_id) is not int
                or event_id < 1
                or event_id >= next_event_id
                or type(time) is not int
                or time < now
                or type(priority) is not int
                or type(sequence) is not int
                or sequence < 0
                or sequence >= next_sequence
                or sequence in seen_sequences
                or type(generation) is not int
                or generation < 0
                or (
                    interval is not None
                    and (type(interval) is not int or interval <= 0)
                )
                or type(callback_instance_id) is not int
                or callback_instance_id not in callbacks
                or event_id in restored_events
            ):
                raise ValueError("MASON event continuation record is invalid")
            seen_sequences.add(sequence)
            event = _Event(
                time,
                priority,
                sequence,
                generation,
                callbacks[callback_instance_id],
                interval,
            )
            restored_events[event_id] = event
            restored_queue.append((time, priority, sequence, event_id, generation))
        if len({event.callback for event in restored_events.values()}) > len(callbacks):
            raise ValueError("MASON callback identity records are inconsistent")
        used_callback_ids = {
            record["callback_instance_id"] for record in event_records
        }
        if used_callback_ids != set(callbacks):
            raise ValueError("MASON checkpoint contains unused callback records")
        if restored_events and (
            next_event_id <= max(restored_events)
            or next_sequence <= max(seen_sequences)
        ):
            raise ValueError(
                "MASON checkpoint counters precede pending event identities"
            )
        heapq.heapify(restored_queue)
        self._now = now
        self._next_event_id = next_event_id
        self._next_sequence = next_sequence
        self._events = restored_events
        self._queue = restored_queue

    def run_until(self, until_time: Time) -> int:
        """Execute events at or before the horizon (legacy inclusive operation)."""
        return self._run(until_time, inclusive=True)

    def run_before(self, horizon: int) -> int:
        """Execute events strictly before horizon; leave horizon events pending."""
        return self._run(horizon, inclusive=False)

    def _run(self, until_time: Time, *, inclusive: bool) -> int:
        self._validate_time(until_time, "run horizon")
        if until_time < self._now:
            raise ValueError("run horizon cannot be earlier than current time")
        if self._running:
            raise RuntimeError("scheduler execution is not re-entrant")
        if self._failed:
            raise RuntimeError("scheduler cannot continue after callback failure")
        self._running = True
        executed = 0
        try:
            while self._queue and (
                self._queue[0][0] <= until_time
                if inclusive
                else self._queue[0][0] < until_time
            ):
                time, _, _, event_id, generation = heapq.heappop(self._queue)
                event = self._events.get(event_id)
                if event is None or event.generation != generation:
                    continue
                self._now = time
                try:
                    event.callback(EventHandle(event_id, self._owner_token), time)
                except Exception:
                    self._failed = True
                    raise
                executed += 1
                current = self._events.get(event_id)
                if current is None or current.generation != generation:
                    continue
                if event.interval is None:
                    del self._events[event_id]
                else:
                    self._insert(
                        event_id,
                        event.time + event.interval,
                        event.priority,
                        event.callback,
                        event.interval,
                        generation + 1,
                    )
            self._now = until_time
            return executed
        finally:
            self._running = False

    def _insert(
        self,
        event_id: int,
        time: Time,
        priority: int,
        callback: EventCallback,
        interval: Time | None,
        generation: int,
    ) -> None:
        sequence = self._next_sequence
        self._next_sequence += 1
        event = _Event(time, priority, sequence, generation, callback, interval)
        self._events[event_id] = event
        heapq.heappush(self._queue, (time, priority, sequence, event_id, generation))

    @staticmethod
    def _validate_time(value: Time, label: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{label} must be a non-negative integer tick")

    @staticmethod
    def _validate_priority(priority: int) -> None:
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise ValueError("priority must be an integer")

    @staticmethod
    def _validate_callback(callback: EventCallback) -> None:
        if not callable(callback):
            raise ValueError("callback must be callable")

    def _validate_handle(self, handle: EventHandle) -> None:
        if (
            not isinstance(handle, EventHandle)
            or handle._owner is not self._owner_token
        ):
            raise ValueError("handle must belong to this scheduler")
