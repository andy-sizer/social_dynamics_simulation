"""SimPy-style generator-process discrete-event environment (Prototype 3)."""

from __future__ import annotations

import heapq
from collections.abc import Generator
from dataclasses import dataclass
from threading import get_ident
from typing import Any, TypeAlias

Time: TypeAlias = int


@dataclass(frozen=True, slots=True)
class Timeout:
    """A process suspension for a non-negative model-time duration."""

    delay: Time


class Event:
    """Single-fire event that can resume waiting processes."""

    def __init__(self, environment: Environment, event_id: int) -> None:
        self._environment = environment
        self.event_id = event_id
        self._triggered = False
        self._value: Any = None
        self._waiters: list[int] = []

    @property
    def triggered(self) -> bool:
        return self._triggered

    def succeed(self, value: Any = None) -> None:
        """Trigger this event once and resume its waiting processes."""
        if self._triggered:
            raise RuntimeError("event has already been triggered")
        self._environment._succeed_event(self, value)


class Process:
    """Managed generator process; state is owned by its environment."""

    def __init__(
        self,
        environment: Environment,
        process_id: int,
        generator: Generator[Any, Any, Any],
    ) -> None:
        self._environment = environment
        self.process_id = process_id
        self._generator = generator
        self._started = False
        self._alive = True
        self._value: Any = None

    @property
    def alive(self) -> bool:
        return self._alive

    @property
    def value(self) -> Any:
        if self._alive:
            raise RuntimeError("process has not completed")
        return self._value


class Environment:
    """Deterministic generator-process discrete-event simulation environment.

    Processes yield Timeout objects or Events. A timeout suspends a process
    until the specified duration has elapsed. An event suspends it until the
    event succeeds. Same-time resumptions are ordered by insertion sequence.
    run(until=t) includes events at t and then advances the clock to t.
    """

    def __init__(self) -> None:
        self._owner_token = object()
        self._now: Time = 0
        self._queue: list[tuple[Time, int, int, Any]] = []
        self._processes: dict[int, Process] = {}
        self._next_process_id = 1
        self._next_event_id = 1
        self._sequence = 0
        self._running = False
        self._failed = False
        self._closed = False
        self._owner_thread_id = get_ident()

    @property
    def now(self) -> Time:
        return self._now

    @property
    def failed(self) -> bool:
        return self._failed


    @property
    def process_count(self) -> int:
        """Number of processes registered with this environment."""
        return len(self._processes)

    @property
    def active_process_count(self) -> int:
        """Number of processes whose generator has not terminated."""
        return sum(process.alive for process in self._processes.values())

    @property
    def pending_event_count(self) -> int:
        """Number of queued resumptions."""
        return len(self._queue)

    @property
    def is_quiescent(self) -> bool:
        """Whether live processes remain but none is currently runnable."""
        return not self._queue and self.active_process_count > 0

    @property
    def is_complete(self) -> bool:
        """Whether every process registered in this environment has terminated."""
        return bool(self._processes) and self.active_process_count == 0

    def close(self) -> None:
        """Close all live generator continuations; safe to call repeatedly."""
        self._assert_owner_thread()
        if self._closed and self.active_process_count == 0:
            return
        if self._running:
            raise RuntimeError("cannot close an environment while it is running")
        self._closed = True
        self._queue.clear()
        first_error = None
        for process in reversed(tuple(self._processes.values())):
            if not process.alive:
                continue
            try:
                process._generator.close()
                process._alive = False
            except Exception as exc:
                if first_error is None:
                    first_error = exc
        if first_error is not None:
            raise RuntimeError(
                "one or more process generators failed to close"
            ) from first_error

    def timeout(self, delay: Time) -> Timeout:
        self._validate_time(delay, "timeout delay")
        if delay < 0:
            raise ValueError("timeout delay cannot be negative")
        return Timeout(delay)

    def event(self) -> Event:
        self._assert_owner_thread()
        event = Event(self, self._next_event_id)
        self._next_event_id += 1
        return event

    def process(self, generator: Generator[Any, Any, Any]) -> Process:
        self._assert_owner_thread()
        if self._closed:
            raise RuntimeError("environment is closed")
        if not isinstance(generator, Generator):
            raise ValueError("process requires a generator")
        process = Process(self, self._next_process_id, generator)
        self._next_process_id += 1
        self._processes[process.process_id] = process
        self._schedule(self._now, process.process_id, None)
        return process

    def run(self, until: Time | None = None) -> int:
        """Run through the inclusive horizon (legacy native operation)."""
        return self._run(until, inclusive=True)

    def run_before(self, horizon: int) -> int:
        """Run strictly before horizon; work at horizon remains pending."""
        return self._run(horizon, inclusive=False)

    def _run(self, until: Time | None, *, inclusive: bool) -> int:
        self._assert_owner_thread()
        if self._closed:
            raise RuntimeError("environment is closed")
        if until is not None:
            self._validate_time(until, "run horizon")
            if until < self._now:
                raise ValueError("run horizon cannot be earlier than current time")
        if self._running:
            raise RuntimeError("environment execution is not re-entrant")
        if self._failed:
            raise RuntimeError("environment cannot continue after process failure")
        self._running = True
        executed = 0
        try:
            while self._queue and (
                until is None
                or (
                    self._queue[0][0] <= until
                    if inclusive
                    else self._queue[0][0] < until
                )
            ):
                time, _, process_id, value = heapq.heappop(self._queue)
                process = self._processes[process_id]
                if not process._alive:
                    continue
                self._now = time
                try:
                    yielded = (
                        next(process._generator)
                        if not process._started
                        else process._generator.send(value)
                    )
                    process._started = True
                    if isinstance(yielded, Timeout):
                        self._validate_time(yielded.delay, "timeout delay")
                        if yielded.delay < 0:
                            raise ValueError("timeout delay cannot be negative")
                        self._schedule(self._now + yielded.delay, process_id, None)
                    elif isinstance(yielded, Event):
                        if yielded._environment is not self:
                            raise ValueError("event belongs to another environment")
                        if yielded._triggered:
                            self._schedule(self._now, process_id, yielded._value)
                        else:
                            yielded._waiters.append(process_id)
                    else:
                        raise TypeError(
                            "process must yield a Timeout or Event instance"
                        )
                except StopIteration as stopped:
                    process._alive = False
                    process._value = stopped.value
                except Exception:
                    self._failed = True
                    raise
                executed += 1
            if until is not None:
                self._now = until
            return executed
        finally:
            self._running = False

    def _succeed_event(self, event: Event, value: Any) -> None:
        self._assert_owner_thread()
        if self._closed:
            raise RuntimeError("environment is closed")
        if event._environment is not self:
            raise ValueError("event belongs to another environment")
        event._triggered = True
        event._value = value
        for process_id in event._waiters:
            self._schedule(self._now, process_id, value)
        event._waiters.clear()

    def _schedule(self, time: Time, process_id: int, value: Any) -> None:
        sequence = self._sequence
        self._sequence += 1
        heapq.heappush(self._queue, (time, sequence, process_id, value))

    def _assert_owner_thread(self) -> None:
        if get_ident() != self._owner_thread_id:
            raise RuntimeError(
                "process environment operations are confined to the creating thread"
            )

    @staticmethod
    def _validate_time(value: Time, label: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{label} must be a non-negative integer tick")
