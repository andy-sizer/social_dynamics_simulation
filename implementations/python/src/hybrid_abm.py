"""Mesa-style hybrid ABM scheduler prototype for V3.0.2."""

from __future__ import annotations

import heapq
from collections.abc import Callable, Mapping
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


EventCallback: TypeAlias = Callable[[EventHandle, Time], None]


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

    def export_checkpoint_state(self) -> dict[str, object]:
        """Export recurring process and irregular event continuation state."""
        if self._running or self._failed:
            raise RuntimeError("cannot checkpoint a running or failed hybrid scheduler")
        process_records = []
        for stage, process_id, process in self._processes:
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
                    f"hybrid process {process.name!r} lacks a checkpoint state codec"
                )
            state = export_state()
            if not isinstance(state, Mapping):
                raise RuntimeError(
                    "hybrid process checkpoint state must be a JSON object"
                )
            process_records.append(
                {
                    "process_id": process_id,
                    "name": process.name,
                    "stage": stage,
                    "checkpoint_process_id": checkpoint_id,
                    "state_schema_version": schema_version,
                    "step_count": self._process_steps[process_id],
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
                        "pending hybrid event callback lacks a checkpoint state codec"
                    )
                state = export_state()
                if not isinstance(state, Mapping):
                    raise RuntimeError(
                        "hybrid callback checkpoint state must be a JSON object"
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
        for time, priority, sequence, kind, item_id, generation in self._queue:
            if kind == "process":
                process = next(
                    (entry for entry in self._processes if entry[1] == item_id), None
                )
                if process is not None and generation == self._process_steps[item_id]:
                    queue_records.append(
                        {
                            "kind": "process",
                            "time": time,
                            "priority": priority,
                            "sequence": sequence,
                            "item_id": item_id,
                            "generation": generation,
                        }
                    )
            elif kind == "event":
                event = self._events.get(item_id)
                if event is not None and event.generation == generation:
                    queue_records.append(
                        {
                            "kind": "event",
                            "time": time,
                            "priority": priority,
                            "sequence": sequence,
                            "item_id": item_id,
                            "generation": generation,
                        }
                    )
        process_queue_ids = {
            record["item_id"] for record in queue_records if record["kind"] == "process"
        }
        event_queue_ids = {
            record["item_id"] for record in queue_records if record["kind"] == "event"
        }
        if process_queue_ids != {item[1] for item in self._processes}:
            raise RuntimeError("Mesa process activation queue is incomplete")
        if event_queue_ids != set(self._events):
            raise RuntimeError("Mesa pending event queue is incomplete")
        if len({record["sequence"] for record in queue_records}) != len(queue_records):
            raise RuntimeError("Mesa queue contains duplicate insertion sequences")
        return {
            "schema_version": "mesa-hybrid-state-v1",
            "now": self._now,
            "step_size": self._step_size,
            "started": self._started,
            "next_event_id": self._next_event_id,
            "sequence": self._sequence,
            "processes": process_records,
            "callbacks": callback_records,
            "events": event_records,
            "queue": sorted(queue_records, key=lambda item: item["sequence"]),
        }

    def restore_checkpoint_state(
        self,
        payload: object,
        process_resolver: Callable[[str, str, Mapping[str, object]], HybridProcess],
        callback_resolver: Callable[[str, str, Mapping[str, object]], Callable],
    ) -> None:
        """Restore process activations and event queue without executing model work."""
        if (
            self._running
            or self._started
            or self._failed
            or self._queue
            or self._events
        ):
            raise RuntimeError("Mesa checkpoint restore requires a fresh scheduler")
        if not isinstance(payload, dict) or set(payload) != {
            "schema_version",
            "now",
            "step_size",
            "started",
            "next_event_id",
            "sequence",
            "processes",
            "callbacks",
            "events",
            "queue",
        }:
            raise ValueError("Mesa hybrid checkpoint fields are invalid")
        if payload["schema_version"] != "mesa-hybrid-state-v1":
            raise ValueError("unsupported Mesa hybrid checkpoint schema")
        if (
            type(payload["step_size"]) is not int
            or payload["step_size"] != self._step_size
        ):
            raise ValueError("Mesa hybrid step size does not match checkpoint")
        now = payload["now"]
        next_event_id = payload["next_event_id"]
        sequence = payload["sequence"]
        if type(now) is not int or now < 0:
            raise ValueError("Mesa hybrid time must be non-negative")
        if type(next_event_id) is not int or next_event_id < 1:
            raise ValueError("Mesa next_event_id must be positive")
        if type(sequence) is not int or sequence < 0:
            raise ValueError("Mesa sequence counter must be non-negative")
        if payload["started"] is not True:
            raise ValueError("Mesa checkpoint must represent a started scheduler")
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
                "Mesa checkpoint process, callback, event and queue values must be lists"
            )
        for record in process_records:
            if not isinstance(record, dict) or set(record) != {
                "process_id",
                "name",
                "stage",
                "checkpoint_process_id",
                "state_schema_version",
                "step_count",
                "state",
            }:
                raise ValueError("Mesa process checkpoint fields are invalid")
            process_id = record["process_id"]
            if type(process_id) is not int or process_id != len(self._processes) + 1:
                raise ValueError("Mesa process IDs must be contiguous and canonical")
            checkpoint_id = record["checkpoint_process_id"]
            schema_version = record["state_schema_version"]
            state = record["state"]
            if (
                not isinstance(record["name"], str)
                or not record["name"]
                or type(record["stage"]) is not int
                or type(record["step_count"]) is not int
                or record["step_count"] < 0
                or not isinstance(checkpoint_id, str)
                or not checkpoint_id
                or not isinstance(schema_version, str)
                or not schema_version
                or not isinstance(state, dict)
            ):
                raise ValueError("Mesa process identity or state is invalid")
            process = process_resolver(checkpoint_id, schema_version, state)
            if (
                getattr(process, "checkpoint_process_id", None) != checkpoint_id
                or getattr(process, "checkpoint_state_schema_version", None)
                != schema_version
                or getattr(process, "name", None) != record["name"]
                or getattr(process, "stage", None) != record["stage"]
            ):
                raise ValueError(
                    "Mesa process resolver returned an incompatible process"
                )
            restore_state = getattr(process, "restore_checkpoint_state", None)
            if not callable(restore_state):
                raise NotImplementedError(
                    "Mesa process has no checkpoint restore codec"
                )
            restore_state(state)
            self.register(process)
            self._process_steps[process_id] = record["step_count"]
        callbacks: dict[int, Callable] = {}
        callback_object_ids: set[int] = set()
        for expected_id, record in enumerate(callback_records):
            if not isinstance(record, dict) or set(record) != {
                "instance_id",
                "callback_id",
                "state_schema_version",
                "state",
            }:
                raise ValueError("Mesa callback checkpoint fields are invalid")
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
                raise ValueError("Mesa callback identity or state is invalid")
            callback = callback_resolver(callback_id, schema_version, state)
            if (
                not callable(callback)
                or getattr(callback, "checkpoint_callback_id", None) != callback_id
                or getattr(callback, "checkpoint_state_schema_version", None)
                != schema_version
                or id(callback) in callback_object_ids
            ):
                raise ValueError(
                    "Mesa callback resolver returned an incompatible callback"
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
                raise ValueError("Mesa event checkpoint fields are invalid")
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
                raise ValueError("Mesa event continuation record is invalid")
            restored_events[event_id] = _Event(
                time,
                priority,
                event_sequence,
                generation,
                callbacks[callback_instance_id],
            )
        restored_queue = []
        seen_sequences: set[int] = set()
        process_queue_ids: set[int] = set()
        event_queue_ids: set[int] = set()
        for record in queue_records:
            if not isinstance(record, dict) or set(record) != {
                "kind",
                "time",
                "priority",
                "sequence",
                "item_id",
                "generation",
            }:
                raise ValueError("Mesa queue checkpoint fields are invalid")
            kind = record["kind"]
            time = record["time"]
            priority = record["priority"]
            item_id = record["item_id"]
            item_generation = record["generation"]
            item_sequence = record["sequence"]
            if (
                kind not in {"process", "event"}
                or type(time) is not int
                or time < now
                or type(priority) is not int
                or type(item_id) is not int
                or type(item_generation) is not int
                or item_generation < 0
                or (kind == "process" and time % self._step_size != 0)
                or type(item_sequence) is not int
                or item_sequence < 0
                or item_sequence >= sequence
                or item_sequence in seen_sequences
            ):
                raise ValueError("Mesa queued continuation entry is invalid")
            if kind == "process":
                process_entry = next(
                    (item for item in self._processes if item[1] == item_id), None
                )
                if (
                    process_entry is None
                    or item_generation != self._process_steps[item_id]
                    or priority != process_entry[0]
                    or item_id in process_queue_ids
                ):
                    raise ValueError("Mesa process activation queue is inconsistent")
                process_queue_ids.add(item_id)
            else:
                event = restored_events.get(item_id)
                if (
                    event is None
                    or event.generation != item_generation
                    or event.time != time
                    or event.priority != priority
                    or event.sequence != item_sequence
                    or item_id in event_queue_ids
                ):
                    raise ValueError(
                        "Mesa event queue is inconsistent with event records"
                    )
                event_queue_ids.add(item_id)
            seen_sequences.add(item_sequence)
            restored_queue.append(
                (time, priority, item_sequence, kind, item_id, item_generation)
            )
        if process_queue_ids != {item[1] for item in self._processes}:
            raise ValueError(
                "Mesa checkpoint must contain one pending activation per process"
            )
        if event_queue_ids != set(restored_events):
            raise ValueError(
                "Mesa checkpoint must contain one queue entry per pending event"
            )
        if set(callbacks) != {
            record["callback_instance_id"] for record in event_records
        }:
            raise ValueError("Mesa checkpoint contains unused callback records")
        if restored_events and next_event_id <= max(restored_events):
            raise ValueError("Mesa next event ID precedes pending event identities")
        if seen_sequences and sequence <= max(seen_sequences):
            raise ValueError("Mesa sequence counter precedes pending queue entries")
        heapq.heapify(restored_queue)
        self._now = now
        self._next_event_id = next_event_id
        self._sequence = sequence
        self._events = restored_events
        self._queue = restored_queue
        self._started = True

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
