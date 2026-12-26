"""AnyLogic-style engine-level hybrid scheduler prototype for V3.0.2."""

from __future__ import annotations

import heapq
from collections.abc import Callable, Mapping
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


EventCallback: TypeAlias = Callable[[EventHandle, Time], None]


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

    def export_checkpoint_state(self) -> dict[str, object]:
        """Export integration boundary, process state and pending event state."""
        if self._running or self._failed or self._advancing_until is not None:
            raise RuntimeError("cannot checkpoint a running or failed hybrid engine")
        process_records = []
        for process_id, (_, process) in enumerate(self._processes):
            checkpoint_id = getattr(process, "checkpoint_process_id", None)
            schema_version = getattr(process, "checkpoint_state_schema_version", None)
            export_state = getattr(process, "export_checkpoint_state", None)
            if (
                not isinstance(checkpoint_id, str)
                or not checkpoint_id
                or not isinstance(schema_version, str)
                or not schema_version
                or not callable(export_state)
            ):
                raise NotImplementedError(
                    f"time-advance process {process.name!r} lacks a checkpoint state codec"
                )
            state = export_state()
            if not isinstance(state, Mapping):
                raise RuntimeError(
                    "engine process checkpoint state must be a JSON object"
                )
            process_records.append(
                {
                    "process_id": process_id,
                    "name": process.name,
                    "checkpoint_process_id": checkpoint_id,
                    "state_schema_version": schema_version,
                    "state": dict(state),
                }
            )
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
                        "pending engine event callback lacks a checkpoint state codec"
                    )
                state = export_state()
                if not isinstance(state, Mapping):
                    raise RuntimeError(
                        "engine callback checkpoint state must be a JSON object"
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
                    "callback_instance_id": callback_instance_id,
                }
            )
        queue_records = []
        for time, priority, sequence, event_id, generation in self._queue:
            event = self._events.get(event_id)
            if event is not None and event.generation == generation:
                queue_records.append(
                    {
                        "time": time,
                        "priority": priority,
                        "sequence": sequence,
                        "event_id": event_id,
                        "generation": generation,
                    }
                )
        if {record["event_id"] for record in queue_records} != set(self._events):
            raise RuntimeError("engine pending event queue is incomplete")
        if len({record["sequence"] for record in queue_records}) != len(queue_records):
            raise RuntimeError("engine event queue contains duplicate sequences")
        return {
            "schema_version": "engine-hybrid-state-v1",
            "now": self._now,
            "integration_step": self._integration_step,
            "next_integration_time": self._next_integration_time,
            "next_event_id": self._next_event_id,
            "sequence": self._sequence,
            "started": self._started,
            "processes": process_records,
            "callbacks": callback_records,
            "events": event_records,
            "queue": sorted(queue_records, key=lambda item: item["sequence"]),
        }

    def restore_checkpoint_state(
        self,
        payload: object,
        process_resolver: Callable[
            [str, str, Mapping[str, object]], TimeAdvanceProcess
        ],
        callback_resolver: Callable[[str, str, Mapping[str, object]], EventCallback],
    ) -> None:
        """Restore time-advance processes and event queue without executing work."""
        if (
            self._running
            or self._started
            or self._failed
            or self._events
            or self._queue
            or self._advancing_until is not None
        ):
            raise RuntimeError("engine checkpoint restore requires a fresh engine")
        if not isinstance(payload, dict) or set(payload) != {
            "schema_version",
            "now",
            "integration_step",
            "next_integration_time",
            "next_event_id",
            "sequence",
            "started",
            "processes",
            "callbacks",
            "events",
            "queue",
        }:
            raise ValueError("engine hybrid checkpoint fields are invalid")
        if payload["schema_version"] != "engine-hybrid-state-v1":
            raise ValueError("unsupported engine hybrid checkpoint schema")
        if (
            type(payload["integration_step"]) is not int
            or payload["integration_step"] != self._integration_step
        ):
            raise ValueError("engine integration step does not match checkpoint")
        now = payload["now"]
        next_integration_time = payload["next_integration_time"]
        next_event_id = payload["next_event_id"]
        sequence = payload["sequence"]
        if type(now) is not int or now < 0:
            raise ValueError("engine model time must be non-negative")
        if type(next_integration_time) is not int or next_integration_time <= 0:
            raise ValueError("engine next integration boundary must be positive")
        if type(next_event_id) is not int or next_event_id < 1:
            raise ValueError("engine next event ID must be positive")
        if type(sequence) is not int or sequence < 0:
            raise ValueError("engine insertion sequence must be non-negative")
        if payload["started"] is not True:
            raise ValueError("engine checkpoint must represent a started engine")
        process_records = payload["processes"]
        callback_records = payload["callbacks"]
        event_records = payload["events"]
        queue_records = payload["queue"]
        if not all(
            isinstance(value, list)
            for value in (
                process_records,
                callback_records,
                event_records,
                queue_records,
            )
        ):
            raise ValueError(
                "engine checkpoint process, callback, event and queue values must be lists"
            )
        for expected_id, record in enumerate(process_records):
            if not isinstance(record, dict) or set(record) != {
                "process_id",
                "name",
                "checkpoint_process_id",
                "state_schema_version",
                "state",
            }:
                raise ValueError("engine process checkpoint fields are invalid")
            process_id = record["process_id"]
            checkpoint_id = record["checkpoint_process_id"]
            schema_version = record["state_schema_version"]
            state = record["state"]
            if (
                type(process_id) is not int
                or process_id != expected_id
                or not isinstance(record["name"], str)
                or not record["name"]
                or not isinstance(checkpoint_id, str)
                or not checkpoint_id
                or not isinstance(schema_version, str)
                or not schema_version
                or not isinstance(state, dict)
            ):
                raise ValueError("engine process identity or state is invalid")
            process = process_resolver(checkpoint_id, schema_version, state)
            if (
                getattr(process, "checkpoint_process_id", None) != checkpoint_id
                or getattr(process, "checkpoint_state_schema_version", None)
                != schema_version
                or getattr(process, "name", None) != record["name"]
            ):
                raise ValueError(
                    "engine process resolver returned an incompatible process"
                )
            restore_state = getattr(process, "restore_checkpoint_state", None)
            if not callable(restore_state):
                raise NotImplementedError(
                    "engine process has no checkpoint restore codec"
                )
            restore_state(state)
            self.register(process)
        callbacks: dict[int, EventCallback] = {}
        callback_object_ids: set[int] = set()
        for expected_id, record in enumerate(callback_records):
            if not isinstance(record, dict) or set(record) != {
                "instance_id",
                "callback_id",
                "state_schema_version",
                "state",
            }:
                raise ValueError("engine callback checkpoint fields are invalid")
            callback_id = record["callback_id"]
            schema_version = record["state_schema_version"]
            state = record["state"]
            if (
                type(record["instance_id"]) is not int
                or record["instance_id"] != expected_id
                or not isinstance(callback_id, str)
                or not callback_id
                or not isinstance(schema_version, str)
                or not schema_version
                or not isinstance(state, dict)
            ):
                raise ValueError("engine callback identity or state is invalid")
            callback = callback_resolver(callback_id, schema_version, state)
            if (
                not callable(callback)
                or getattr(callback, "checkpoint_callback_id", None) != callback_id
                or getattr(callback, "checkpoint_state_schema_version", None)
                != schema_version
                or id(callback) in callback_object_ids
            ):
                raise ValueError(
                    "engine callback resolver returned an incompatible callback"
                )
            callback_object_ids.add(id(callback))
            callbacks[expected_id] = callback
        restored_events: dict[int, _Event] = {}
        for record in event_records:
            if not isinstance(record, dict) or set(record) != {
                "event_id",
                "time",
                "priority",
                "sequence",
                "generation",
                "callback_instance_id",
            }:
                raise ValueError("engine event checkpoint fields are invalid")
            event_id = record["event_id"]
            time = record["time"]
            priority = record["priority"]
            event_sequence = record["sequence"]
            generation = record["generation"]
            callback_instance_id = record["callback_instance_id"]
            if (
                type(event_id) is not int
                or event_id < 1
                or event_id >= next_event_id
                or type(time) is not int
                or time < now
                or type(priority) is not int
                or type(event_sequence) is not int
                or event_sequence < 0
                or event_sequence >= sequence
                or type(generation) is not int
                or generation < 0
                or type(callback_instance_id) is not int
                or callback_instance_id not in callbacks
                or event_id in restored_events
            ):
                raise ValueError("engine event continuation record is invalid")
            restored_events[event_id] = _Event(
                time,
                priority,
                event_sequence,
                generation,
                callbacks[callback_instance_id],
            )
        restored_queue = []
        seen_sequences: set[int] = set()
        for record in queue_records:
            if not isinstance(record, dict) or set(record) != {
                "time",
                "priority",
                "sequence",
                "event_id",
                "generation",
            }:
                raise ValueError("engine event queue checkpoint fields are invalid")
            time = record["time"]
            priority = record["priority"]
            event_sequence = record["sequence"]
            event_id = record["event_id"]
            generation = record["generation"]
            event = restored_events.get(event_id)
            if (
                type(time) is not int
                or time < now
                or type(priority) is not int
                or type(event_sequence) is not int
                or event_sequence < 0
                or event_sequence >= sequence
                or event_sequence in seen_sequences
                or type(event_id) is not int
                or type(generation) is not int
                or generation < 0
                or event is None
                or event.time != time
                or event.priority != priority
                or event.sequence != event_sequence
                or event.generation != generation
            ):
                raise ValueError(
                    "engine event queue is inconsistent with event records"
                )
            seen_sequences.add(event_sequence)
            restored_queue.append(
                (time, priority, event_sequence, event_id, generation)
            )
        if {record["event_id"] for record in queue_records} != set(restored_events):
            raise ValueError(
                "engine checkpoint must contain one queue entry per pending event"
            )
        if set(callbacks) != {
            record["callback_instance_id"] for record in event_records
        }:
            raise ValueError("engine checkpoint contains unused callback records")
        if restored_events and next_event_id <= max(restored_events):
            raise ValueError("engine next event ID precedes pending event identities")
        if seen_sequences and sequence <= max(seen_sequences):
            raise ValueError("engine sequence counter precedes pending queue entries")
        heapq.heapify(restored_queue)
        self._now = now
        self._next_integration_time = next_integration_time
        self._next_event_id = next_event_id
        self._sequence = sequence
        self._events = restored_events
        self._queue = restored_queue
        self._started = True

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
