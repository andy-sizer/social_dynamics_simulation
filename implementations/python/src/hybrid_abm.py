"""Mesa-style hybrid ABM scheduler prototype for V3.0.2."""

from __future__ import annotations

import heapq
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Protocol, TypeAlias

Time: TypeAlias = int


@dataclass(frozen=True, slots=True)
class HybridContext:
    """Context for one recurring fixed-step process activation."""

    time: Time
    step_index: int


class HybridProcess(Protocol):
    name: str
    stage: int

    def step(self, context: HybridContext) -> None:
        """Execute one recurring ABM process activation."""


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


class HybridABM:
    """Combine recurring staged ABM activations with irregular events.

    Recurring processes activate at the current time and then at fixed
    intervals. Irregular one-off events share the same priority queue.
    Ordering is by model time, integer priority (lower first), then insertion
    sequence. run_until(t) is inclusive and advances the clock to t.
    """

    def __init__(self, *, step_size: Time = 1) -> None:
        self._validate_time(step_size, "step size")
        if step_size <= 0:
            raise ValueError("step size must be greater than zero")
        self._step_size = step_size
        self._owner_token = object()
        self._now: Time = 0
        self._queue: list[tuple[Time, int, int, str, int, int]] = []
        self._processes: list[tuple[int, int, HybridProcess]] = []
        self._process_names: set[str] = set()
        self._process_steps: dict[int, int] = {}
        self._events: dict[int, _Event] = {}
        self._next_event_id = 1
        self._sequence = 0
        self._started = False
        self._running = False
        self._failed = False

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

    def register(self, process: HybridProcess) -> None:
        if self._started:
            raise RuntimeError("process registration is closed after run begins")
        name = getattr(process, "name", None)
        stage = getattr(process, "stage", None)
        if not isinstance(name, str) or not name.strip():
            raise ValueError("process name must be a non-empty string")
        if isinstance(stage, bool) or not isinstance(stage, int):
            raise ValueError("process stage must be an integer")
        if not callable(getattr(process, "step", None)):
            raise ValueError("process must provide a callable step(context)")
        if name in self._process_names:
            raise ValueError(f"duplicate process name: {name}")
        process_id = len(self._processes) + 1
        self._process_names.add(name)
        self._processes.append((stage, process_id, process))
        self._process_steps[process_id] = 0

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
        """Execute work at or before the horizon (legacy inclusive operation)."""
        return self._run(until_time, inclusive=True)

    def run_before(self, horizon: int) -> int:
        """Execute work strictly before horizon; leave horizon work pending."""
        return self._run(horizon, inclusive=False)

    def _run(self, until_time: Time, *, inclusive: bool) -> int:
        self._validate_time(until_time, "run horizon")
        if until_time < self._now:
            raise ValueError("run horizon cannot be earlier than current time")
        if self._running:
            raise RuntimeError("scheduler execution is not re-entrant")
        if self._failed:
            raise RuntimeError("scheduler cannot continue after callback failure")
        self._started = True
        self._running = True
        executed = 0
        try:
            if not self._process_steps and not self._events and not self._queue:
                self._now = until_time
                return 0
            if not any(item[3] == "process" for item in self._queue):
                for stage, process_id, _ in sorted(
                    self._processes, key=lambda item: (item[0], item[1])
                ):
                    self._push(self._now, stage, "process", process_id, 0)
            while self._queue and (
                self._queue[0][0] <= until_time
                if inclusive
                else self._queue[0][0] < until_time
            ):
                time, _, _, kind, item_id, generation = heapq.heappop(self._queue)
                self._now = time
                try:
                    if kind == "process":
                        process_entry = next(
                            item for item in self._processes if item[1] == item_id
                        )
                        process = process_entry[2]
                        step_index = self._process_steps[item_id]
                        process.step(HybridContext(time, step_index))
                        self._process_steps[item_id] = step_index + 1
                        self._push(
                            time + self._step_size,
                            process_entry[0],
                            "process",
                            item_id,
                            generation + 1,
                        )
                    else:
                        event = self._events.get(item_id)
                        if event is None or event.generation != generation:
                            continue
                        event.callback(EventHandle(item_id, self._owner_token), time)
                        current = self._events.get(item_id)
                        if current is not None and current.generation == generation:
                            del self._events[item_id]
                    executed += 1
                except Exception:
                    self._failed = True
                    raise
            self._now = until_time
            return executed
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
        heapq.heappush(
            self._queue, (time, priority, sequence, "event", event_id, generation)
        )

    def _push(
        self, time: Time, priority: int, kind: str, item_id: int, generation: int
    ) -> None:
        sequence = self._sequence
        self._sequence += 1
        heapq.heappush(
            self._queue, (time, priority, sequence, kind, item_id, generation)
        )

    def _validate_handle(self, handle: EventHandle) -> None:
        if (
            not isinstance(handle, EventHandle)
            or handle._owner is not self._owner_token
        ):
            raise ValueError("handle must belong to this scheduler")

    @staticmethod
    def _validate_priority(priority: int) -> None:
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise ValueError("priority must be an integer")

    @staticmethod
    def _validate_time(value: Time, label: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{label} must be a non-negative integer tick")
