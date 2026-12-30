"""Explicit, data-driven logical-process continuation for SimPy-style DES."""

from __future__ import annotations

import heapq
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any, Protocol

from .process_des import Environment, Event, Timeout


@dataclass(frozen=True, slots=True)
class ProcessComplete:
    """Terminal result returned by a logical process."""

    value: Any = None


class LogicalProcess(Protocol):
    """State-machine process; it never exposes or serialises a generator frame."""

    state_schema_version: str

    def resume(self, value: Any, now: int) -> Timeout | Event | ProcessComplete:
        """Advance the process and return its next suspension or completion."""

    def export_state(self) -> Mapping[str, Any]:
        """Return versioned, JSON-compatible process-owned state."""

    def import_state(self, state: Mapping[str, Any]) -> None:
        """Restore process-owned state."""


ProcessFactory = Callable[
    [Any, "LogicalProcessEnvironment", str, Mapping[str, Any]], LogicalProcess
]


def _portable_json(value: object, label: str) -> object:
    def validate(item: object, path: str = "$") -> None:
        if isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str):
                    raise ValueError(f"{label} key at {path} must be a string")
                validate(child, f"{path}.{key}")
        elif isinstance(item, (list, tuple)):
            for index, child in enumerate(item):
                validate(child, f"{path}[{index}]")

    validate(value)
    try:
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} is not portable JSON: {exc}") from exc
    return value


def _portable_mapping(value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be a mapping")
    return dict(_portable_json(dict(value), label))


class LogicalProcessFactoryRegistry:
    """Run-scoped registry of factories for explicit logical-process types."""

    def __init__(self) -> None:
        self._factories: dict[tuple[str, str], ProcessFactory] = {}

    def register(
        self, process_type_id: str, schema_version: str, factory: ProcessFactory
    ) -> None:
        if not isinstance(process_type_id, str) or not process_type_id.strip():
            raise ValueError("process_type_id must be a non-empty string")
        if not isinstance(schema_version, str) or not schema_version.strip():
            raise ValueError("process factory schema_version must be non-empty")
        if not callable(factory):
            raise TypeError("process factory must be callable")
        key = (process_type_id, schema_version)
        if key in self._factories:
            raise ValueError(f"duplicate process factory: {process_type_id}")
        self._factories[key] = factory

    def has_factory(self, process_type_id: str, schema_version: str) -> bool:
        return (process_type_id, schema_version) in self._factories

    def create(
        self,
        run_context: Any,
        environment: LogicalProcessEnvironment,
        process_id: str,
        process_type_id: str,
        schema_version: str,
        payload: Mapping[str, Any],
    ) -> LogicalProcess:
        factory = self._factories.get((process_type_id, schema_version))
        if factory is None:
            raise ValueError(
                f"unknown process factory or schema: {process_type_id}@{schema_version}"
            )
        process = factory(run_context, environment, process_id, payload)
        if (
            not isinstance(getattr(process, "state_schema_version", None), str)
            or not process.state_schema_version.strip()
            or not callable(getattr(process, "resume", None))
            or not callable(getattr(process, "export_state", None))
            or not callable(getattr(process, "import_state", None))
        ):
            raise TypeError(
                f"factory {process_type_id!r} did not return a portable logical process"
            )
        return process


@dataclass(slots=True)
class LogicalProcessHandle:
    """Stable process identity and lifecycle exposed to callers."""

    process_id: str
    process_type_id: str
    factory_schema_version: str
    factory_payload: dict[str, Any]
    process: LogicalProcess
    _alive: bool = True
    _value: Any = None
    suspension: dict[str, Any] | None = None

    @property
    def alive(self) -> bool:
        return self._alive

    @property
    def value(self) -> Any:
        if self._alive:
            raise RuntimeError("process has not completed")
        return self._value


class LogicalProcessEnvironment(Environment):
    """Environment for explicit logical processes with portable continuation."""

    STATE_SCHEMA_VERSION = "logical-process-environment-v1"

    def __init__(
        self,
        factory_registry: LogicalProcessFactoryRegistry,
        run_context: Any,
    ) -> None:
        if not isinstance(factory_registry, LogicalProcessFactoryRegistry):
            raise TypeError("factory_registry must be a LogicalProcessFactoryRegistry")
        super().__init__()
        self._factory_registry = factory_registry
        self._run_context = run_context
        self._processes: dict[str, LogicalProcessHandle] = {}
        self._logical_events: dict[int, Event] = {}
        self._staged_events: dict[int, Event] | None = None
        self._started = False

    def event(self) -> Event:
        self._assert_owner_thread()
        if self._closed:
            raise RuntimeError("environment is closed")
        if self._staged_events is not None:
            raise RuntimeError(
                "process factories must rebind events by ID during restore"
            )
        event = Event(self, self._next_event_id)
        self._next_event_id += 1
        self._logical_events[event.event_id] = event
        return event

    def event_by_id(self, event_id: int) -> Event:
        """Resolve an event by its stable checkpoint identity."""
        self._assert_owner_thread()
        events = (
            self._staged_events
            if self._staged_events is not None
            else self._logical_events
        )
        try:
            return events[event_id]
        except KeyError as exc:
            raise KeyError(f"unknown logical event ID: {event_id}") from exc

    def process(
        self,
        process_id: str,
        process_type_id: str,
        factory_schema_version: str,
        factory_payload: Mapping[str, Any] | None = None,
    ) -> LogicalProcessHandle:
        """Create a process by stable ID and registered factory identity."""
        self._assert_owner_thread()
        if self._closed:
            raise RuntimeError("environment is closed")
        if self._started:
            raise RuntimeError("process registration is closed after run begins")
        if not isinstance(process_id, str) or not process_id.strip():
            raise ValueError("process_id must be a non-empty stable string")
        if process_id in self._processes:
            raise ValueError(f"duplicate logical process ID: {process_id}")
        payload = _portable_mapping(
            {} if factory_payload is None else factory_payload,
            "process factory payload",
        )
        process = self._factory_registry.create(
            self._run_context,
            self,
            process_id,
            process_type_id,
            factory_schema_version,
            payload,
        )
        handle = LogicalProcessHandle(
            process_id,
            process_type_id,
            factory_schema_version,
            payload,
            process,
        )
        self._processes[process_id] = handle
        self._enqueue(handle, self._now, None, "runnable")
        return handle

    def _enqueue(
        self,
        handle: LogicalProcessHandle,
        time: int,
        value: Any,
        kind: str,
    ) -> None:
        self._validate_time(time, "process resume time")
        if time < self._now:
            raise ValueError("process resume time cannot precede current time")
        sequence = self._sequence
        self._sequence += 1
        heapq.heappush(self._queue, (time, sequence, handle.process_id, value))
        handle.suspension = {
            "kind": kind,
            "time": time,
            "sequence": sequence,
            "resume_payload": value,
        }

    def _succeed_event(self, event: Event, value: Any) -> None:
        self._assert_owner_thread()
        if self._closed:
            raise RuntimeError("environment is closed")
        if event._environment is not self:
            raise ValueError("event belongs to another environment")
        if event._triggered:
            raise RuntimeError("event has already been triggered")
        event._triggered = True
        event._value = value
        for process_id in tuple(event._waiters):
            handle = self._processes.get(process_id)
            if handle is not None and handle.alive:
                self._enqueue(handle, self._now, value, "runnable")
        event._waiters.clear()

    def _run(self, until: int | None, *, inclusive: bool) -> int:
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
        self._started = True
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
                handle = self._processes[process_id]
                if not handle.alive:
                    continue
                self._now = time
                handle.suspension = None
                try:
                    action = handle.process.resume(value, self._now)
                    if isinstance(action, Timeout):
                        self._validate_time(action.delay, "timeout delay")
                        self._enqueue(handle, self._now + action.delay, None, "timeout")
                    elif isinstance(action, Event):
                        if action._environment is not self:
                            raise ValueError("event belongs to another environment")
                        if action.triggered:
                            self._enqueue(handle, self._now, action._value, "runnable")
                        else:
                            action._waiters.append(process_id)
                            handle.suspension = {
                                "kind": "event_wait",
                                "event_id": action.event_id,
                                "waiter_order": len(action._waiters) - 1,
                            }
                    elif isinstance(action, ProcessComplete):
                        _portable_json(action.value, "process completion value")
                        handle._alive = False
                        handle._value = action.value
                        handle.suspension = {"kind": "completed"}
                    else:
                        raise TypeError(
                            "logical process must return Timeout, Event, or ProcessComplete"
                        )
                except Exception:
                    self._failed = True
                    raise
                executed += 1
            if until is not None:
                self._now = until
            return executed
        finally:
            self._running = False

    def close(self) -> None:
        """Close live logical processes and release queued resumptions."""
        self._assert_owner_thread()
        if self._closed and self.active_process_count == 0:
            return
        if self._running:
            raise RuntimeError("cannot close an environment while it is running")
        self._closed = True
        self._queue.clear()
        for handle in reversed(tuple(self._processes.values())):
            if not handle.alive:
                continue
            closer = getattr(handle.process, "close", None)
            if callable(closer):
                closer()
            handle._alive = False
            handle.suspension = {"kind": "completed"}

    def export_state(self) -> dict[str, object]:
        """Export process suspensions, event/waiter state and ordering counters."""
        self._assert_owner_thread()
        if self._closed:
            raise RuntimeError("cannot export a closed environment")
        if self._running:
            raise RuntimeError("logical-process export requires a completed safe point")
        if self._failed:
            raise RuntimeError("cannot export a failed environment")

        processes: list[dict[str, object]] = []
        for order, handle in enumerate(self._processes.values()):
            process = handle.process
            state_schema = process.state_schema_version
            process_state = _portable_mapping(
                process.export_state(), f"process {handle.process_id!r} state"
            )
            suspension = handle.suspension
            if suspension is None:
                raise RuntimeError(
                    f"logical process {handle.process_id!r} has no suspension record"
                )
            result = None
            if not handle.alive:
                result = _portable_json(handle._value, "process completion value")
            processes.append(
                {
                    "process_id": handle.process_id,
                    "process_type_id": handle.process_type_id,
                    "factory_schema_version": handle.factory_schema_version,
                    "factory_payload": handle.factory_payload,
                    "state_schema_version": state_schema,
                    "state": process_state,
                    "registration_order": order,
                    "alive": handle.alive,
                    "result": result,
                    "suspension": dict(suspension),
                }
            )

        events: list[dict[str, object]] = []
        for event_id, event in sorted(self._logical_events.items()):
            value = (
                _portable_json(event._value, f"event {event_id} value")
                if event.triggered
                else None
            )
            events.append(
                {
                    "event_id": event_id,
                    "triggered": event.triggered,
                    "value": value,
                    "waiters": list(event._waiters),
                }
            )

        return {
            "schema_version": self.STATE_SCHEMA_VERSION,
            "now": self._now,
            "started": self._started,
            "next_event_id": self._next_event_id,
            "next_sequence": self._sequence,
            "processes": processes,
            "events": events,
        }

    def import_state(self, state: Mapping[str, object]) -> None:
        """Validate factories, suspensions and waiters before publishing state."""
        self._assert_owner_thread()
        if self._running or self._closed or self._failed:
            raise RuntimeError("logical-process import requires a healthy safe point")
        if not isinstance(state, Mapping):
            raise ValueError("logical-process environment state must be a mapping")
        required = {
            "schema_version",
            "now",
            "started",
            "next_event_id",
            "next_sequence",
            "processes",
            "events",
        }
        if (
            set(state) != required
            or state["schema_version"] != self.STATE_SCHEMA_VERSION
        ):
            raise ValueError("logical-process environment schema or fields are invalid")

        def integer(value: object, label: str, *, minimum: int = 0) -> int:
            if type(value) is not int or value < minimum:
                raise ValueError(f"{label} must be an integer >= {minimum}")
            return value

        now = integer(state["now"], "now")
        started = state["started"]
        if type(started) is not bool:
            raise ValueError("started must be a boolean")
        next_event_id = integer(state["next_event_id"], "next_event_id", minimum=1)
        next_sequence = integer(state["next_sequence"], "next_sequence")
        raw_processes = state["processes"]
        raw_events = state["events"]
        if not isinstance(raw_processes, list) or not isinstance(raw_events, list):
            raise ValueError("processes and events must be lists")

        staged_events: dict[int, Event] = {}
        max_event_id = 0
        for raw in raw_events:
            if not isinstance(raw, Mapping) or set(raw) != {
                "event_id",
                "triggered",
                "value",
                "waiters",
            }:
                raise ValueError("logical event record fields are invalid")
            event_id = integer(raw["event_id"], "event_id", minimum=1)
            triggered = raw["triggered"]
            if type(triggered) is not bool:
                raise ValueError("event triggered flag must be a boolean")
            value = raw["value"]
            if triggered:
                _portable_json(value, f"event {event_id} value")
            elif value is not None:
                raise ValueError("untriggered event cannot carry a value")
            waiters = raw["waiters"]
            if not isinstance(waiters, list) or any(
                not isinstance(item, str) or not item.strip() for item in waiters
            ):
                raise ValueError("event waiters must be stable process IDs")
            if len(set(waiters)) != len(waiters) or (triggered and waiters):
                raise ValueError("event waiter ordering/state is invalid")
            if event_id in staged_events:
                raise ValueError("duplicate logical event ID")
            event = Event(self, event_id)
            event._triggered = triggered
            event._value = value
            event._waiters = list(waiters)
            staged_events[event_id] = event
            max_event_id = max(max_event_id, event_id)

        if next_event_id <= max_event_id:
            raise ValueError("next_event_id must exceed all event IDs")

        process_specs: list[dict[str, Any]] = []
        process_ids: set[str] = set()
        queue_records: list[tuple[int, int, str, Any]] = []
        queue_sequences: set[int] = set()
        waiter_refs: dict[int, list[tuple[str, int]]] = {
            event_id: [] for event_id in staged_events
        }
        max_sequence = -1
        for order, raw in enumerate(raw_processes):
            if not isinstance(raw, Mapping) or set(raw) != {
                "process_id",
                "process_type_id",
                "factory_schema_version",
                "factory_payload",
                "state_schema_version",
                "state",
                "registration_order",
                "alive",
                "result",
                "suspension",
            }:
                raise ValueError("logical process record fields are invalid")
            process_id = raw["process_id"]
            process_type_id = raw["process_type_id"]
            factory_version = raw["factory_schema_version"]
            state_version = raw["state_schema_version"]
            if any(
                not isinstance(value, str) or not value.strip()
                for value in (
                    process_id,
                    process_type_id,
                    factory_version,
                    state_version,
                )
            ):
                raise ValueError(
                    "logical process identities and schemas must be non-empty"
                )
            if process_id in process_ids:
                raise ValueError("duplicate stable process ID")
            process_ids.add(process_id)
            if integer(raw["registration_order"], "registration_order") != order:
                raise ValueError("logical process registration order does not match")
            if not self._factory_registry.has_factory(process_type_id, factory_version):
                raise ValueError(
                    f"unknown process factory or schema: {process_type_id}@{factory_version}"
                )
            factory_payload = _portable_mapping(
                raw["factory_payload"], "process factory payload"
            )
            process_state = _portable_mapping(raw["state"], "process state")
            alive = raw["alive"]
            if type(alive) is not bool:
                raise ValueError("process alive flag must be a boolean")
            result = raw["result"]
            suspension = raw["suspension"]
            if not isinstance(suspension, Mapping):
                raise ValueError("process suspension must be a mapping")
            kind = suspension.get("kind")
            if alive and kind in {"runnable", "timeout"}:
                if set(suspension) != {
                    "kind",
                    "time",
                    "sequence",
                    "resume_payload",
                }:
                    raise ValueError("queued process suspension fields are invalid")
                time = integer(suspension["time"], "process resume time")
                sequence = integer(suspension["sequence"], "process sequence")
                if time < now or sequence in queue_sequences:
                    raise ValueError("queued process time/sequence is invalid")
                resume_payload = _portable_json(
                    suspension["resume_payload"], "process resume payload"
                )
                queue_sequences.add(sequence)
                queue_records.append((time, sequence, process_id, resume_payload))
                max_sequence = max(max_sequence, sequence)
            elif alive and kind == "event_wait":
                if set(suspension) != {"kind", "event_id", "waiter_order"}:
                    raise ValueError("event-wait suspension fields are invalid")
                event_id = integer(
                    suspension["event_id"], "waiting event ID", minimum=1
                )
                waiter_order = integer(suspension["waiter_order"], "event waiter order")
                event = staged_events.get(event_id)
                if event is None or event.triggered:
                    raise ValueError("process waits on a missing or triggered event")
                if waiter_order >= len(event._waiters):
                    raise ValueError("event waiter order is out of range")
                if event._waiters[waiter_order] != process_id:
                    raise ValueError(
                        "event waiter order does not match process suspension"
                    )
                waiter_refs[event_id].append((process_id, waiter_order))
            elif not alive and kind == "completed":
                if set(suspension) != {"kind"}:
                    raise ValueError("completed process suspension fields are invalid")
                _portable_json(result, "process completion value")
            else:
                raise ValueError(
                    "process lifecycle and suspension reason are inconsistent"
                )
            if alive and result is not None:
                raise ValueError("live process cannot have a completion result")
            process_specs.append(
                {
                    "process_id": process_id,
                    "process_type_id": process_type_id,
                    "factory_schema_version": factory_version,
                    "factory_payload": factory_payload,
                    "state_schema_version": state_version,
                    "state": process_state,
                    "alive": alive,
                    "result": result,
                    "suspension": dict(suspension),
                }
            )

        for event_id, event in staged_events.items():
            references = sorted(waiter_refs[event_id], key=lambda item: item[1])
            if [process_id for process_id, _ in references] != event._waiters:
                raise ValueError("event waiter list does not match process suspensions")

        if next_sequence <= max_sequence:
            raise ValueError("next_sequence must exceed all pending process sequences")

        if list(self._processes) != [spec["process_id"] for spec in process_specs]:
            raise ValueError(
                "checkpoint process set/order does not match provider registration"
            )
        for spec in process_specs:
            registered = self._processes[spec["process_id"]]
            if (
                registered.process_type_id != spec["process_type_id"]
                or registered.factory_schema_version != spec["factory_schema_version"]
                or registered.process.state_schema_version
                != spec["state_schema_version"]
                or json.dumps(
                    registered.factory_payload, sort_keys=True, separators=(",", ":")
                )
                != json.dumps(
                    spec["factory_payload"], sort_keys=True, separators=(",", ":")
                )
            ):
                raise ValueError(
                    f"checkpoint process definition does not match {spec['process_id']!r}"
                )
        if not started and (
            now != 0
            or any(not spec["alive"] for spec in process_specs)
            or any(
                spec["suspension"].get("kind") != "runnable"
                or spec["suspension"].get("time") != 0
                for spec in process_specs
                if spec["alive"]
            )
        ):
            raise ValueError("unstarted environment has advanced process state")

        # Factories can resolve checkpoint events without publishing staged state.
        staged_processes: dict[str, LogicalProcessHandle] = {}
        self._staged_events = staged_events
        try:
            for spec in process_specs:
                process = self._factory_registry.create(
                    self._run_context,
                    self,
                    spec["process_id"],
                    spec["process_type_id"],
                    spec["factory_schema_version"],
                    spec["factory_payload"],
                )
                if process.state_schema_version != spec["state_schema_version"]:
                    raise ValueError(
                        "logical process state schema does not match checkpoint"
                    )
                process.import_state(spec["state"])
                handle = LogicalProcessHandle(
                    spec["process_id"],
                    spec["process_type_id"],
                    spec["factory_schema_version"],
                    spec["factory_payload"],
                    process,
                    spec["alive"],
                    spec["result"],
                    spec["suspension"],
                )
                staged_processes[handle.process_id] = handle
        finally:
            self._staged_events = None

        self._logical_events = staged_events
        self._processes = staged_processes
        self._queue = queue_records
        heapq.heapify(self._queue)
        self._now = now
        self._started = started
        self._next_event_id = next_event_id
        self._sequence = next_sequence
