"""AnyLogic-style engine-level hybrid scheduler prototype for V3.0.2."""

from __future__ import annotations

import heapq
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Protocol, TypeAlias

Time: TypeAlias = int


@dataclass(frozen=True, slots=True)
class AdvanceContext:
    """A positive-duration half-open interval [start_time, end_time)."""

    start_time: Time
    end_time: Time

    @property
    def delta(self) -> Time:
        return self.end_time - self.start_time


class TimeAdvanceProcess(Protocol):
    name: str

    def advance(self, context: AdvanceContext) -> None:
        """Advance continuous or time-dependent state over this interval."""


@dataclass(frozen=True, slots=True)
class EventHandle:
    event_id: int
    _owner: object = field(repr=False, compare=False)


@dataclass(frozen=True, slots=True)
class _Event:
    time: Time
    priority: int
    sequence: int
    generation: int
    callback: Callable[[EventHandle, Time], None]


class EngineHybrid:
    """Hybrid engine separating positive-time advancement from zero-time events.

    Time-advance processes receive half-open intervals between integration
    boundaries and discrete event times. Discrete callbacks execute at an exact
    model tick without advancing the clock. The integration grid is anchored
    at zero; event times may split an integration interval. At a shared
    boundary, time-advance processes run first, followed by discrete events.
    The V3 runtime adapter uses run_before(T), which leaves work at T pending;
    run_until(T) remains an inclusive legacy prototype operation.
    """

    def __init__(self, *, integration_step: Time = 1) -> None:
        self._validate_time(integration_step, "integration step")
        if integration_step <= 0:
            raise ValueError("integration step must be greater than zero")
        self._integration_step = integration_step
        self._next_integration_time = integration_step
        self._owner_token = object()
        self._now: Time = 0
        self._processes: list[tuple[int, TimeAdvanceProcess]] = []
        self._process_names: set[str] = set()
        self._events: dict[int, _Event] = {}
        self._queue: list[tuple[Time, int, int, int, int]] = []
        self._next_event_id = 1
        self._sequence = 0
        self._started = False
        self._running = False
        self._failed = False
        self._advancing_until: Time | None = None

    @property
    def now(self) -> Time:
        return self._now

    @property
    def failed(self) -> bool:
        return self._failed

    @property
    def process_count(self) -> int:
        return len(self._processes)

    @property
    def pending_event_count(self) -> int:
        return len(self._events)

    def register(self, process: TimeAdvanceProcess) -> None:
        if self._started:
            raise RuntimeError("process registration is closed after run begins")
        name = getattr(process, "name", None)
        callback = getattr(process, "advance", None)
        if not isinstance(name, str) or not name.strip():
            raise ValueError("process name must be a non-empty string")
        if not callable(callback):
            raise ValueError("process must provide a callable advance(context)")
        if name in self._process_names:
            raise ValueError(f"duplicate process name: {name}")
        self._process_names.add(name)
        self._processes.append((len(self._processes), process))

    def schedule_at(
        self,
        time: Time,
        callback: Callable[[EventHandle, Time], None],
        *,
        priority: int = 0,
    ) -> EventHandle:
        self._validate_time(time, "event time")
        self._validate_priority(priority)
        if not callable(callback):
            raise ValueError("callback must be callable")
        if time < self._now:
            raise ValueError("event time cannot be earlier than current time")
        if self._advancing_until is not None and time < self._advancing_until:
            raise ValueError("cannot schedule before active advancement endpoint")
        handle = EventHandle(self._next_event_id, self._owner_token)
        self._next_event_id += 1
        self._insert_event(handle.event_id, time, priority, callback, 0)
        return handle

    def cancel(self, handle: EventHandle) -> bool:
        self._validate_handle(handle)
        return self._events.pop(handle.event_id, None) is not None

    def reschedule(
        self, handle: EventHandle, time: Time, *, priority: int | None = None
    ) -> None:
        self._validate_handle(handle)
        self._validate_time(time, "event time")
        if time < self._now:
            raise ValueError("event time cannot be earlier than current time")
        if self._advancing_until is not None and time < self._advancing_until:
            raise ValueError("cannot schedule before active advancement endpoint")
        current = self._events.get(handle.event_id)
        if current is None:
            raise KeyError("event handle is not active")
        new_priority = current.priority if priority is None else priority
        self._validate_priority(new_priority)
        self._insert_event(
            handle.event_id,
            time,
            new_priority,
            current.callback,
            current.generation + 1,
        )

    def run_until(self, until_time: Time) -> int:
        """Run through the inclusive horizon (legacy native operation)."""
        return self._run(until_time, inclusive=True)

    def run_before(self, horizon: int) -> int:
        """Advance to horizon, leaving events at horizon pending."""
        return self._run(horizon, inclusive=False)

    def _run(self, until_time: Time, *, inclusive: bool) -> int:
        self._validate_time(until_time, "run horizon")
        if until_time < self._now:
            raise ValueError("run horizon cannot be earlier than current time")
        if self._running:
            raise RuntimeError("engine execution is not re-entrant")
        if self._failed:
            raise RuntimeError("engine cannot continue after process or event failure")
        self._started = True
        self._running = True
        actions_executed = 0
        try:
            while self._now < until_time:
                next_event_time = self._queue[0][0] if self._queue else until_time
                next_integration = (
                    self._next_integration_time if self._processes else until_time
                )
                next_time = min(until_time, next_integration, next_event_time)
                if next_time > self._now:
                    context = AdvanceContext(self._now, next_time)
                    self._advancing_until = next_time
                    try:
                        for _, process in self._processes:
                            process.advance(context)
                        actions_executed += len(self._processes)
                    except Exception:
                        self._failed = True
                        raise
                    finally:
                        self._advancing_until = None
                    self._now = next_time
                    if self._now == self._next_integration_time:
                        self._next_integration_time += self._integration_step
                while (
                    self._queue
                    and self._queue[0][0] <= self._now
                    and (inclusive or self._queue[0][0] < until_time)
                ):
                    time, _, _, event_id, generation = heapq.heappop(self._queue)
                    event = self._events.get(event_id)
                    if event is None or event.generation != generation:
                        continue
                    try:
                        event.callback(EventHandle(event_id, self._owner_token), time)
                    except Exception:
                        self._failed = True
                        raise
                    actions_executed += 1
                    current = self._events.get(event_id)
                    if current is not None and current.generation == generation:
                        del self._events[event_id]
                if next_time == until_time and not (
                    self._queue
                    and (
                        self._queue[0][0] <= until_time
                        if inclusive
                        else self._queue[0][0] < until_time
                    )
                ):
                    break
            if self._now < until_time:
                context = AdvanceContext(self._now, until_time)
                try:
                    for _, process in self._processes:
                        process.advance(context)
                    actions_executed += len(self._processes)
                except Exception:
                    self._failed = True
                    raise
                self._now = until_time
            while self._queue and (
                self._queue[0][0] <= until_time
                if inclusive
                else self._queue[0][0] < until_time
            ):
                time, _, _, event_id, generation = heapq.heappop(self._queue)
                event = self._events.get(event_id)
                if event is None or event.generation != generation:
                    continue
                try:
                    event.callback(EventHandle(event_id, self._owner_token), time)
                except Exception:
                    self._failed = True
                    raise
                actions_executed += 1
                current = self._events.get(event_id)
                if current is not None and current.generation == generation:
                    del self._events[event_id]
            self._now = until_time
            return actions_executed
        finally:
            self._running = False

    def _insert_event(
        self,
        event_id: int,
        time: Time,
        priority: int,
        callback: Callable[[EventHandle, Time], None],
        generation: int,
    ) -> None:
        sequence = self._sequence
        self._sequence += 1
        self._events[event_id] = _Event(time, priority, sequence, generation, callback)
        heapq.heappush(self._queue, (time, priority, sequence, event_id, generation))

    def _validate_handle(self, handle: EventHandle) -> None:
        if (
            not isinstance(handle, EventHandle)
            or handle._owner is not self._owner_token
        ):
            raise ValueError("handle must belong to this engine")

    @staticmethod
    def _validate_priority(priority: int) -> None:
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise ValueError("priority must be an integer")

    @staticmethod
    def _validate_time(value: Time, label: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{label} must be a non-negative integer tick")
