"""Explicit restricted state translators for scheduler-pair experiments.

These translators preserve only the documented subsets they validate. They
are deliberately not registered as runtime transfer profiles: exact model,
callback-handle and producer semantics must be established before a directed
pair can be marked SUPPORTED.
"""

# ruff: noqa: I001

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from social_dynamics_simulation.scheduling.adapters.fixed_step_mason_event_pump import (
    EVENT_PUMP_NAME,
    EVENT_PUMP_STAGE,
    EVENT_PUMP_STATE_SCHEMA,
)
from social_dynamics_simulation.scheduling.engines.portable_hybrid_abm import (
    PortableHybridABM,
)
from social_dynamics_simulation.scheduling.engines.portable_mason_scheduler import (
    PortableMasonEventScheduler,
)
from social_dynamics_simulation.core.process_contracts import (
    RECURRING_PROCESS_PROTOCOL_VERSION,
)
from social_dynamics_simulation.scheduling.compatibility import (
    SwitchCompatibilityMatrix,
)
from social_dynamics_simulation.scheduling.contracts import (
    PORTABLE_EVENT_REF_SCHEMA_VERSION,
)
from social_dynamics_simulation.scheduling.transfer import (
    SchedulerTransferProfile,
    SchedulerTransferProfileRegistry,
)


class SchedulerPairTranslationError(ValueError):
    """Raised when a scheduler state falls outside a restricted pair profile."""


def _mapping(value: object, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise SchedulerPairTranslationError(f"{label} must be a mapping")
    if any(not isinstance(key, str) for key in value):
        raise SchedulerPairTranslationError(f"{label} keys must be strings")
    return value


def _integer(value: object, label: str, *, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise SchedulerPairTranslationError(f"{label} must be an integer >= {minimum}")
    return value


def _json_mapping(value: object, label: str) -> dict[str, Any]:
    mapping = dict(_mapping(value, label))

    def validate_keys(item: object, path: str = "$") -> None:
        if isinstance(item, Mapping):
            for key, child in item.items():
                if not isinstance(key, str):
                    raise SchedulerPairTranslationError(
                        f"{label} contains a non-string object key at {path}"
                    )
                validate_keys(child, f"{path}.{key}")
        elif isinstance(item, (list, tuple)):
            for index, child in enumerate(item):
                validate_keys(child, f"{path}[{index}]")

    validate_keys(mapping)
    try:
        json.dumps(
            mapping,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise SchedulerPairTranslationError(
            f"{label} must contain portable JSON data"
        ) from exc
    return mapping


def _callback_record(value: object, label: str) -> dict[str, object]:
    callback = _mapping(value, label)
    if set(callback) != {"callback_id", "schema_version", "payload"}:
        raise SchedulerPairTranslationError(f"{label} fields invalid")
    callback_id = callback["callback_id"]
    schema_version = callback["schema_version"]
    if (
        not isinstance(callback_id, str)
        or not callback_id.strip()
        or not isinstance(schema_version, str)
        or not schema_version.strip()
    ):
        raise SchedulerPairTranslationError(f"{label} identity invalid")
    return {
        "callback_id": callback_id,
        "schema_version": schema_version,
        "payload": _json_mapping(callback["payload"], f"{label} payload"),
    }


def fixed_step_to_mesa_hybrid(source_state: Mapping[str, object]) -> dict[str, object]:
    """Translate fixed-step point activations into Mesa unit-step activations.

    The fixed-step process API and Mesa recurring-process API are not declared
    universally interchangeable. This function only maps scheduler state;
    callers must separately establish a dual-compatible process contract.
    """
    state = _mapping(source_state, "fixed-step state")
    required = {"schema_version", "tick", "started", "failed", "processes"}
    if set(state) != required or state["schema_version"] != "fixed-step-state-v2":
        raise SchedulerPairTranslationError("fixed-step state schema or fields invalid")
    tick = _integer(state["tick"], "fixed-step tick")
    if state["started"] is not True or state["failed"] is not False:
        raise SchedulerPairTranslationError("source must be started and healthy")
    raw_processes = state["processes"]
    if not isinstance(raw_processes, list):
        raise SchedulerPairTranslationError("fixed-step processes must be a list")

    by_registration: list[dict[str, Any]] = []
    names: set[str] = set()
    for raw in raw_processes:
        process = _mapping(raw, "fixed-step process record")
        if set(process) != {
            "name",
            "stage",
            "registration_order",
            "state_schema_version",
            "process_protocol_version",
            "state",
        }:
            raise SchedulerPairTranslationError("fixed-step process fields invalid")
        name = process["name"]
        stage = process["stage"]
        order = process["registration_order"]
        schema = process["state_schema_version"]
        if not isinstance(name, str) or not name.strip() or name in names:
            raise SchedulerPairTranslationError("fixed-step process names invalid")
        if type(stage) is not int:
            raise SchedulerPairTranslationError("process stage must be an integer")
        order = _integer(order, "process registration_order")
        if not isinstance(schema, str) or not schema.strip():
            raise SchedulerPairTranslationError("process state schema is invalid")
        if process["process_protocol_version"] != RECURRING_PROCESS_PROTOCOL_VERSION:
            raise SchedulerPairTranslationError(
                "process does not implement the scheduler-neutral recurring protocol"
            )
        by_registration.append(
            {
                "name": name,
                "stage": stage,
                "registration_order": order,
                "state_schema_version": schema,
                "process_protocol_version": process["process_protocol_version"],
                "state": _json_mapping(process["state"], "process state"),
            }
        )
        names.add(name)

    count = len(by_registration)
    if sorted(item["registration_order"] for item in by_registration) != list(
        range(count)
    ):
        raise SchedulerPairTranslationError(
            "process registration order must be contiguous"
        )
    execution_order = sorted(
        by_registration,
        key=lambda item: (item["stage"], item["registration_order"]),
    )
    sequence_by_registration = {
        item["registration_order"]: count * tick + rank
        for rank, item in enumerate(execution_order)
    }
    mesa_processes = []
    for item in sorted(by_registration, key=lambda item: item["registration_order"]):
        order = item["registration_order"]
        mesa_processes.append(
            {
                "process_id": order + 1,
                "name": item["name"],
                "stage": item["stage"],
                "registration_order": order,
                "step_index": tick,
                "state_schema_version": item["state_schema_version"],
                "process_protocol_version": item["process_protocol_version"],
                "state": item["state"],
                "next_activation": {
                    "time": tick,
                    "priority": item["stage"],
                    "sequence": sequence_by_registration[order],
                    "generation": tick,
                },
            }
        )
    return {
        "schema_version": PortableHybridABM.STATE_SCHEMA_VERSION,
        "now": tick,
        "step_size": 1,
        "started": True,
        "next_event_id": 1,
        "next_sequence": count * (tick + 1),
        "processes": mesa_processes,
        "events": [],
    }


def mesa_hybrid_to_fixed_step(source_state: Mapping[str, object]) -> dict[str, object]:
    """Translate Mesa recurring activations into fixed-step process state.

    Requires step_size=1, no irregular events or prior event scheduling, and
    every recurring process activation aligned to the next integer tick.
    """
    state = _mapping(source_state, "Mesa state")
    required = {
        "schema_version",
        "now",
        "step_size",
        "started",
        "next_event_id",
        "next_sequence",
        "processes",
        "events",
    }
    if (
        set(state) != required
        or state["schema_version"] != PortableHybridABM.STATE_SCHEMA_VERSION
    ):
        raise SchedulerPairTranslationError("Mesa state schema or fields invalid")
    tick = _integer(state["now"], "Mesa time")
    if _integer(state["step_size"], "Mesa step_size", minimum=1) != 1:
        raise SchedulerPairTranslationError(
            "restricted translation requires step_size=1"
        )
    if state["started"] is not True:
        raise SchedulerPairTranslationError("Mesa source must be started")
    raw_events = state["events"]
    if not isinstance(raw_events, list):
        raise SchedulerPairTranslationError("Mesa events must be a list")
    if raw_events:
        raise SchedulerPairTranslationError("Mesa pending events are not supported")
    raw_processes = state["processes"]
    if not isinstance(raw_processes, list):
        raise SchedulerPairTranslationError("Mesa processes must be a list")
    count = len(raw_processes)
    if _integer(state["next_event_id"], "Mesa next_event_id", minimum=1) != 1:
        raise SchedulerPairTranslationError(
            "Mesa event scheduling history is unsupported"
        )
    if _integer(state["next_sequence"], "Mesa next_sequence") != count * (tick + 1):
        raise SchedulerPairTranslationError(
            "Mesa event scheduling history is unsupported"
        )

    processes = []
    seen_ids: set[int] = set()
    seen_names: set[str] = set()
    for raw in raw_processes:
        process = _mapping(raw, "Mesa process record")
        if set(process) != {
            "process_id",
            "name",
            "stage",
            "registration_order",
            "step_index",
            "state_schema_version",
            "process_protocol_version",
            "state",
            "next_activation",
        }:
            raise SchedulerPairTranslationError("Mesa process fields invalid")
        process_id = _integer(process["process_id"], "process_id", minimum=1)
        name = process["name"]
        stage = process["stage"]
        order = _integer(process["registration_order"], "registration_order")
        step_index = _integer(process["step_index"], "step_index")
        schema = process["state_schema_version"]
        if (
            not isinstance(name, str)
            or not name.strip()
            or name in seen_names
            or type(stage) is not int
            or process_id != order + 1
            or step_index != tick
            or not isinstance(schema, str)
            or not schema.strip()
            or process["process_protocol_version"] != RECURRING_PROCESS_PROTOCOL_VERSION
        ):
            raise SchedulerPairTranslationError("Mesa process identity/state invalid")
        activation = _mapping(process["next_activation"], "Mesa next_activation")
        if set(activation) != {"time", "priority", "sequence", "generation"}:
            raise SchedulerPairTranslationError("Mesa activation fields invalid")
        if (
            _integer(activation["time"], "activation time") != tick
            or type(activation["priority"]) is not int
            or activation["priority"] != stage
            or _integer(activation["generation"], "activation generation") != tick
        ):
            raise SchedulerPairTranslationError("Mesa activation is not tick-aligned")
        sequence = _integer(activation["sequence"], "activation sequence")
        seen_ids.add(process_id)
        seen_names.add(name)
        processes.append(
            {
                "name": name,
                "stage": stage,
                "registration_order": order,
                "state_schema_version": schema,
                "process_protocol_version": process["process_protocol_version"],
                "state": _json_mapping(process["state"], "process state"),
                "_sequence": sequence,
            }
        )
    if seen_ids != set(range(1, count + 1)):
        raise SchedulerPairTranslationError("Mesa process IDs must be contiguous")
    execution_order = sorted(
        processes,
        key=lambda item: (item["stage"], item["registration_order"]),
    )
    expected_sequences = {
        item["registration_order"]: count * tick + rank
        for rank, item in enumerate(execution_order)
    }
    for process in processes:
        if (
            process.pop("_sequence")
            != expected_sequences[process["registration_order"]]
        ):
            raise SchedulerPairTranslationError(
                "Mesa activation sequence is not canonical"
            )
    return {
        "schema_version": "fixed-step-state-v2",
        "tick": tick,
        "started": True,
        "failed": False,
        "processes": execution_order,
    }


def mason_event_to_mesa_event_only(
    source_state: Mapping[str, object],
) -> dict[str, object]:
    """Translate portable MASON one-off events to an event-only Mesa queue."""
    state = _mapping(source_state, "MASON state")
    required = {"schema_version", "now", "next_event_id", "next_sequence", "events"}
    if (
        set(state) != required
        or state["schema_version"] != PortableMasonEventScheduler.STATE_SCHEMA_VERSION
    ):
        raise SchedulerPairTranslationError("MASON state schema or fields invalid")
    now = _integer(state["now"], "MASON time")
    next_event_id = _integer(state["next_event_id"], "MASON next_event_id", minimum=1)
    next_sequence = _integer(state["next_sequence"], "MASON next_sequence")
    raw_events = state["events"]
    if not isinstance(raw_events, list):
        raise SchedulerPairTranslationError("MASON events must be a list")
    events = []
    for raw in raw_events:
        event = _mapping(raw, "MASON event record")
        if set(event) != {
            "event_id",
            "time",
            "priority",
            "sequence",
            "generation",
            "interval",
            "callback",
            "event_ref_protocol_version",
        }:
            raise SchedulerPairTranslationError("MASON event fields invalid")
        if event["interval"] is not None:
            raise SchedulerPairTranslationError(
                "MASON recurring events are unsupported"
            )
        if event["event_ref_protocol_version"] != PORTABLE_EVENT_REF_SCHEMA_VERSION:
            raise SchedulerPairTranslationError(
                "MASON event does not use portable event references"
            )
        callback = _callback_record(event["callback"], "MASON callback binding")
        events.append(
            {
                "event_id": _integer(event["event_id"], "event_id", minimum=1),
                "time": _integer(event["time"], "event time"),
                "priority": event["priority"],
                "sequence": _integer(event["sequence"], "event sequence"),
                "generation": _integer(event["generation"], "event generation"),
                "callback": callback,
                "event_ref_protocol_version": event["event_ref_protocol_version"],
            }
        )
        if type(event["priority"]) is not int:
            raise SchedulerPairTranslationError("event priority must be an integer")
    _validate_event_counters(events, now, next_event_id, next_sequence)
    return {
        "schema_version": PortableHybridABM.STATE_SCHEMA_VERSION,
        "now": now,
        "step_size": 1,
        "started": True,
        "next_event_id": next_event_id,
        "next_sequence": next_sequence,
        "processes": [],
        "events": events,
    }


def mesa_event_only_to_mason(
    source_state: Mapping[str, object],
) -> dict[str, object]:
    """Translate process-free portable Mesa one-off events to MASON."""
    state = _mapping(source_state, "Mesa state")
    required = {
        "schema_version",
        "now",
        "step_size",
        "started",
        "next_event_id",
        "next_sequence",
        "processes",
        "events",
    }
    if (
        set(state) != required
        or state["schema_version"] != PortableHybridABM.STATE_SCHEMA_VERSION
    ):
        raise SchedulerPairTranslationError("Mesa state schema or fields invalid")
    raw_processes = state["processes"]
    if not isinstance(raw_processes, list):
        raise SchedulerPairTranslationError("Mesa processes must be a list")
    if raw_processes:
        raise SchedulerPairTranslationError("Mesa recurring processes are unsupported")
    if type(state["started"]) is not bool:
        raise SchedulerPairTranslationError("Mesa started flag must be boolean")
    now = _integer(state["now"], "Mesa time")
    _integer(state["step_size"], "Mesa step_size", minimum=1)
    next_event_id = _integer(state["next_event_id"], "Mesa next_event_id", minimum=1)
    next_sequence = _integer(state["next_sequence"], "Mesa next_sequence")
    raw_events = state["events"]
    if not isinstance(raw_events, list):
        raise SchedulerPairTranslationError("Mesa events must be a list")
    events = []
    for raw in raw_events:
        event = _mapping(raw, "Mesa event record")
        if set(event) != {
            "event_id",
            "time",
            "priority",
            "sequence",
            "generation",
            "callback",
            "event_ref_protocol_version",
        }:
            raise SchedulerPairTranslationError("Mesa event fields invalid")
        if event["event_ref_protocol_version"] != PORTABLE_EVENT_REF_SCHEMA_VERSION:
            raise SchedulerPairTranslationError(
                "Mesa event does not use portable event references"
            )
        callback = _callback_record(event["callback"], "Mesa callback binding")
        events.append(
            {
                "event_id": _integer(event["event_id"], "event_id", minimum=1),
                "time": _integer(event["time"], "event time"),
                "priority": event["priority"],
                "sequence": _integer(event["sequence"], "event sequence"),
                "generation": _integer(event["generation"], "event generation"),
                "interval": None,
                "callback": callback,
                "event_ref_protocol_version": event["event_ref_protocol_version"],
            }
        )
        if type(event["priority"]) is not int:
            raise SchedulerPairTranslationError("event priority must be an integer")
    _validate_event_counters(events, now, next_event_id, next_sequence)
    return {
        "schema_version": PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
        "now": now,
        "next_event_id": next_event_id,
        "next_sequence": next_sequence,
        "events": events,
    }


def mason_event_to_engine_hybrid_event_only(
    source_state: Mapping[str, object],
) -> dict[str, object]:
    """Translate portable MASON one-off events to a process-free EngineHybrid."""
    state = _mapping(source_state, "MASON state")
    required = {"schema_version", "now", "next_event_id", "next_sequence", "events"}
    if (
        set(state) != required
        or state["schema_version"] != PortableMasonEventScheduler.STATE_SCHEMA_VERSION
    ):
        raise SchedulerPairTranslationError("MASON state schema or fields invalid")
    now = _integer(state["now"], "MASON time")
    next_event_id = _integer(state["next_event_id"], "MASON next_event_id", minimum=1)
    next_sequence = _integer(state["next_sequence"], "MASON next_sequence")
    raw_events = state["events"]
    if not isinstance(raw_events, list):
        raise SchedulerPairTranslationError("MASON events must be a list")
    events = []
    for raw in raw_events:
        event = _mapping(raw, "MASON event record")
        if set(event) != {
            "event_id",
            "time",
            "priority",
            "sequence",
            "generation",
            "interval",
            "callback",
            "event_ref_protocol_version",
        }:
            raise SchedulerPairTranslationError("MASON event fields invalid")
        if event["interval"] is not None:
            raise SchedulerPairTranslationError(
                "MASON recurring events are unsupported"
            )
        if event["event_ref_protocol_version"] != PORTABLE_EVENT_REF_SCHEMA_VERSION:
            raise SchedulerPairTranslationError(
                "MASON event does not use portable event references"
            )
        priority = event["priority"]
        if type(priority) is not int:
            raise SchedulerPairTranslationError("event priority must be an integer")
        events.append(
            {
                "event_id": _integer(event["event_id"], "event_id", minimum=1),
                "time": _integer(event["time"], "event time"),
                "priority": priority,
                "sequence": _integer(event["sequence"], "event sequence"),
                "generation": _integer(event["generation"], "event generation"),
                "callback": _callback_record(
                    event["callback"], "MASON callback binding"
                ),
                "event_ref_protocol_version": event["event_ref_protocol_version"],
            }
        )
    _validate_event_counters(events, now, next_event_id, next_sequence)
    return {
        "schema_version": "engine-hybrid-continuation-v2",
        "now": now,
        "integration_step": 1,
        "next_integration_time": max(1, now + 1),
        "started": True,
        "next_event_id": next_event_id,
        "next_sequence": next_sequence,
        "processes": [],
        "events": events,
    }


def engine_hybrid_event_only_to_mason(
    source_state: Mapping[str, object],
) -> dict[str, object]:
    """Translate process-free EngineHybrid one-off events to portable MASON."""
    state = _mapping(source_state, "EngineHybrid state")
    required = {
        "schema_version",
        "now",
        "integration_step",
        "next_integration_time",
        "started",
        "next_event_id",
        "next_sequence",
        "processes",
        "events",
    }
    if (
        set(state) != required
        or state["schema_version"] != "engine-hybrid-continuation-v2"
    ):
        raise SchedulerPairTranslationError(
            "EngineHybrid state schema or fields invalid"
        )
    if state["started"] is not True:
        raise SchedulerPairTranslationError("EngineHybrid source must be started")
    processes = state["processes"]
    if not isinstance(processes, list):
        raise SchedulerPairTranslationError("EngineHybrid processes must be a list")
    if processes:
        raise SchedulerPairTranslationError(
            "EngineHybrid time-advance processes are unsupported"
        )
    now = _integer(state["now"], "EngineHybrid time")
    _integer(state["integration_step"], "integration_step", minimum=1)
    _integer(state["next_integration_time"], "next_integration_time", minimum=1)
    next_event_id = _integer(
        state["next_event_id"], "EngineHybrid next_event_id", minimum=1
    )
    next_sequence = _integer(state["next_sequence"], "EngineHybrid next_sequence")
    raw_events = state["events"]
    if not isinstance(raw_events, list):
        raise SchedulerPairTranslationError("EngineHybrid events must be a list")
    events = []
    for raw in raw_events:
        event = _mapping(raw, "EngineHybrid event record")
        if set(event) != {
            "event_id",
            "time",
            "priority",
            "sequence",
            "generation",
            "callback",
            "event_ref_protocol_version",
        }:
            raise SchedulerPairTranslationError("EngineHybrid event fields invalid")
        if event["event_ref_protocol_version"] != PORTABLE_EVENT_REF_SCHEMA_VERSION:
            raise SchedulerPairTranslationError(
                "EngineHybrid event does not use portable event references"
            )
        priority = event["priority"]
        if type(priority) is not int:
            raise SchedulerPairTranslationError("event priority must be an integer")
        events.append(
            {
                "event_id": _integer(event["event_id"], "event_id", minimum=1),
                "time": _integer(event["time"], "event time"),
                "priority": priority,
                "sequence": _integer(event["sequence"], "event sequence"),
                "generation": _integer(event["generation"], "event generation"),
                "interval": None,
                "callback": _callback_record(
                    event["callback"], "EngineHybrid callback binding"
                ),
                "event_ref_protocol_version": event["event_ref_protocol_version"],
            }
        )
    _validate_event_counters(events, now, next_event_id, next_sequence)
    return {
        "schema_version": PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
        "now": now,
        "next_event_id": next_event_id,
        "next_sequence": next_sequence,
        "events": events,
    }


def _validate_mason_event_queue_state(
    value: object,
) -> dict[str, Any]:
    """Validate the complete portable MASON queue, including recurrence."""
    state = _mapping(value, "MASON event-pump queue")
    required = {"schema_version", "now", "next_event_id", "next_sequence", "events"}
    if (
        set(state) != required
        or state["schema_version"] != PortableMasonEventScheduler.STATE_SCHEMA_VERSION
    ):
        raise SchedulerPairTranslationError("MASON event-pump queue schema invalid")
    now = _integer(state["now"], "MASON queue time")
    next_event_id = _integer(state["next_event_id"], "MASON next_event_id", minimum=1)
    next_sequence = _integer(state["next_sequence"], "MASON next_sequence")
    raw_events = state["events"]
    if not isinstance(raw_events, list):
        raise SchedulerPairTranslationError("MASON queue events must be a list")
    events: list[dict[str, Any]] = []
    for raw in raw_events:
        event = _mapping(raw, "MASON queue event")
        expected = {
            "event_id",
            "time",
            "priority",
            "sequence",
            "generation",
            "interval",
            "callback",
            "event_ref_protocol_version",
        }
        if set(event) != expected:
            raise SchedulerPairTranslationError("MASON queue event fields invalid")
        interval = event["interval"]
        if interval is not None:
            interval = _integer(interval, "MASON recurrence interval", minimum=1)
        priority = event["priority"]
        if type(priority) is not int:
            raise SchedulerPairTranslationError(
                "MASON event priority must be an integer"
            )
        if event["event_ref_protocol_version"] != PORTABLE_EVENT_REF_SCHEMA_VERSION:
            raise SchedulerPairTranslationError(
                "MASON event does not use portable event references"
            )
        events.append(
            {
                "event_id": _integer(event["event_id"], "event_id", minimum=1),
                "time": _integer(event["time"], "event time"),
                "priority": priority,
                "sequence": _integer(event["sequence"], "event sequence"),
                "generation": _integer(event["generation"], "event generation"),
                "interval": interval,
                "callback": _callback_record(
                    event["callback"], "MASON callback binding"
                ),
                "event_ref_protocol_version": event["event_ref_protocol_version"],
            }
        )
    _validate_event_counters(events, now, next_event_id, next_sequence)
    return {
        "schema_version": PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
        "now": now,
        "next_event_id": next_event_id,
        "next_sequence": next_sequence,
        "events": events,
    }


def mason_event_to_fixed_step_event_pump(
    source_state: Mapping[str, object],
) -> dict[str, object]:
    """Translate a portable MASON queue into exactly one fixed-step event pump."""
    queue = _validate_mason_event_queue_state(source_state)
    return {
        "schema_version": "fixed-step-state-v2",
        "tick": queue["now"],
        "started": True,
        "failed": False,
        "processes": [
            {
                "name": EVENT_PUMP_NAME,
                "stage": EVENT_PUMP_STAGE,
                "registration_order": 0,
                "state_schema_version": EVENT_PUMP_STATE_SCHEMA,
                "process_protocol_version": RECURRING_PROCESS_PROTOCOL_VERSION,
                "state": {"event_queue": queue},
            }
        ],
    }


def fixed_step_event_pump_to_mason(
    source_state: Mapping[str, object],
) -> dict[str, object]:
    """Translate only the single-process event-pump fixed-step topology to MASON."""
    state = _mapping(source_state, "fixed-step event-pump state")
    required = {"schema_version", "tick", "started", "failed", "processes"}
    if set(state) != required or state["schema_version"] != "fixed-step-state-v2":
        raise SchedulerPairTranslationError("fixed-step event-pump schema invalid")
    tick = _integer(state["tick"], "fixed-step event-pump tick")
    if state["started"] is not True or state["failed"] is not False:
        raise SchedulerPairTranslationError(
            "fixed-step event-pump must be started and healthy"
        )
    processes = state["processes"]
    if not isinstance(processes, list) or len(processes) != 1:
        raise SchedulerPairTranslationError(
            "event-only profile requires exactly one fixed-step event-pump process"
        )
    process = _mapping(processes[0], "fixed-step event-pump process")
    if set(process) != {
        "name",
        "stage",
        "registration_order",
        "state_schema_version",
        "process_protocol_version",
        "state",
    }:
        raise SchedulerPairTranslationError(
            "fixed-step event-pump process fields invalid"
        )
    if (
        process["name"] != EVENT_PUMP_NAME
        or type(process["stage"]) is not int
        or process["stage"] != EVENT_PUMP_STAGE
        or type(process["registration_order"]) is not int
        or process["registration_order"] != 0
        or process["state_schema_version"] != EVENT_PUMP_STATE_SCHEMA
        or process["process_protocol_version"] != RECURRING_PROCESS_PROTOCOL_VERSION
    ):
        raise SchedulerPairTranslationError(
            "fixed-step process is not the approved MASON event-pump protocol"
        )
    process_state = _mapping(process["state"], "event-pump process state")
    if set(process_state) != {"event_queue"}:
        raise SchedulerPairTranslationError("event-pump process state fields invalid")
    queue = _validate_mason_event_queue_state(process_state["event_queue"])
    if queue["now"] != tick:
        raise SchedulerPairTranslationError(
            "event-pump queue clock must equal fixed-step safe-point tick"
        )
    return queue


def _validate_event_counters(
    events: list[dict[str, Any]],
    now: int,
    next_event_id: int,
    next_sequence: int,
) -> None:
    seen_ids: set[int] = set()
    seen_sequences: set[int] = set()
    for event in events:
        if event["time"] < now:
            raise SchedulerPairTranslationError("pending event precedes scheduler time")
        if event["event_id"] in seen_ids or event["sequence"] in seen_sequences:
            raise SchedulerPairTranslationError("event IDs/sequences must be unique")
        seen_ids.add(event["event_id"])
        seen_sequences.add(event["sequence"])
    if seen_ids and next_event_id <= max(seen_ids):
        raise SchedulerPairTranslationError("next_event_id does not exceed pending IDs")
    if seen_sequences and next_sequence <= max(seen_sequences):
        raise SchedulerPairTranslationError(
            "next_sequence does not exceed pending sequences"
        )


def build_restricted_scheduler_transfer_profiles() -> SchedulerTransferProfileRegistry:
    """Build the eight evidence-backed restricted directed transfer profiles.

    SW-D15 is limited to the portable, event-only fixed-step pump topology.
    The default SchedulerRuntime matrix remains NOT_ASSESSED.
    """
    registry = SchedulerTransferProfileRegistry()
    fixed_evidence = (
        "implementations/python/tests/test_fixed_step_mesa_pair_semantics.py",
        "implementations/python/tests/test_scheduler_pair_runtime_contracts.py",
        "SW-D14",
    )
    event_evidence = (
        "implementations/python/tests/test_mason_mesa_event_pair_semantics.py",
        "implementations/python/tests/test_scheduler_pair_runtime_contracts.py",
        "SW-D13",
    )
    engine_event_evidence = (
        "implementations/python/tests/test_mason_engine_event_pair_semantics.py",
        "implementations/python/tests/test_scheduler_pair_runtime_contracts.py",
        "SW-D13",
    )
    fixed_event_pump_evidence = (
        "implementations/python/tests/test_mason_fixed_step_event_pair_semantics.py",
        "implementations/python/tests/test_scheduler_pair_runtime_contracts.py",
        "SW-D15 restricted event-only pump v1",
    )
    profiles = (
        SchedulerTransferProfile(
            "fixed_step",
            "mesa_hybrid_abm",
            "fixed-mesa-neutral-process-v1",
            "fixed-step-state-v2",
            PortableHybridABM.STATE_SCHEMA_VERSION,
            fixed_step_to_mesa_hybrid,
            fixed_evidence,
        ),
        SchedulerTransferProfile(
            "mesa_hybrid_abm",
            "fixed_step",
            "mesa-fixed-neutral-process-v1",
            PortableHybridABM.STATE_SCHEMA_VERSION,
            "fixed-step-state-v2",
            mesa_hybrid_to_fixed_step,
            fixed_evidence,
        ),
        SchedulerTransferProfile(
            "mason_event",
            "mesa_hybrid_abm",
            "mason-mesa-portable-event-only-v1",
            PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
            PortableHybridABM.STATE_SCHEMA_VERSION,
            mason_event_to_mesa_event_only,
            event_evidence,
        ),
        SchedulerTransferProfile(
            "mesa_hybrid_abm",
            "mason_event",
            "mesa-mason-portable-event-only-v1",
            PortableHybridABM.STATE_SCHEMA_VERSION,
            PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
            mesa_event_only_to_mason,
            event_evidence,
        ),
        SchedulerTransferProfile(
            "mason_event",
            "engine_hybrid",
            "mason-engine-portable-event-only-v1",
            PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
            "engine-hybrid-continuation-v2",
            mason_event_to_engine_hybrid_event_only,
            engine_event_evidence,
        ),
        SchedulerTransferProfile(
            "engine_hybrid",
            "mason_event",
            "engine-mason-portable-event-only-v1",
            "engine-hybrid-continuation-v2",
            PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
            engine_hybrid_event_only_to_mason,
            engine_event_evidence,
        ),
        SchedulerTransferProfile(
            "mason_event",
            "fixed_step",
            "mason-fixed-step-event-pump-v1",
            PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
            "fixed-step-state-v2",
            mason_event_to_fixed_step_event_pump,
            fixed_event_pump_evidence,
        ),
        SchedulerTransferProfile(
            "fixed_step",
            "mason_event",
            "fixed-step-mason-event-pump-v1",
            "fixed-step-state-v2",
            PortableMasonEventScheduler.STATE_SCHEMA_VERSION,
            fixed_step_event_pump_to_mason,
            fixed_event_pump_evidence,
        ),
    )
    for profile in profiles:
        registry.register(profile)
    return registry


def build_restricted_scheduler_switching() -> tuple[
    SchedulerTransferProfileRegistry, SwitchCompatibilityMatrix
]:
    """Return opt-in profiles and a matrix supporting only evidenced restricted pairs.

    This helper is intentionally explicit: the default SchedulerRuntime matrix
    remains entirely NOT_ASSESSED. Applications must opt into this bounded
    evidence-backed configuration.
    """
    profiles = build_restricted_scheduler_transfer_profiles()
    matrix = SwitchCompatibilityMatrix()
    for profile in profiles.profiles:
        matrix.assess(
            profile.source_scheduler_id,
            profile.target_scheduler_id,
            "SUPPORTED",
            feature_profile=profile.profile_id,
            evidence_refs=profile.evidence_refs,
        )
    return profiles, matrix
