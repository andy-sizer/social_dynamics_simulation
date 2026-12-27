"""Deterministic priority-queue event scheduler for V3.0.2 Prototype 2.

The scheduler advances model time to the next due event. Equal-time events
are ordered by integer priority (lower values first), then insertion sequence.
"""

from __future__ import annotations

import heapq
from collections.abc import Callable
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

    def run_until(self, until_time: Time) -> int:
        """Execute events at or before the horizon (legacy inclusive operation)."""
        return self._run(until_time, inclusive=True)

    def run_before(self, horizon: int, *, max_events: int | None = None) -> int:
        """Execute events strictly before horizon; leave horizon events pending.

        max_events is an optional fail-stop guard for bounded event-pump
        execution. Exceeding it fails the scheduler rather than dropping work.
        """
        return self._run(horizon, inclusive=False, max_events=max_events)

    def _run(
        self,
        until_time: Time,
        *,
        inclusive: bool,
        max_events: int | None = None,
    ) -> int:
        self._validate_time(until_time, "run horizon")
        if until_time < self._now:
            raise ValueError("run horizon cannot be earlier than current time")
        if max_events is not None and (type(max_events) is not int or max_events < 1):
            raise ValueError("max_events must be a positive integer or None")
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
                time, priority, sequence, event_id, generation = heapq.heappop(
                    self._queue
                )
                event = self._events.get(event_id)
                if event is None or event.generation != generation:
                    continue
                if max_events is not None and executed >= max_events:
                    heapq.heappush(
                        self._queue, (time, priority, sequence, event_id, generation)
                    )
                    self._failed = True
                    raise RuntimeError(
                        "event dispatch limit exceeded before exclusive horizon"
                    )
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
