"""Tests for portable MASON-style event queue continuation state."""

import pytest

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.contracts import PortableEventRef
from social_dynamics_simulation.scheduling.engines.portable_mason_scheduler import (
    PortableMasonEventScheduler,
)


def build_registry(calls):
    registry = CallbackRegistry()
    registry.register(
        "counter.append.v1",
        "counter-payload-v1",
        lambda payload: lambda handle, tick: calls.append((payload["label"], tick)),
    )
    return registry


def test_export_restore_preserves_order_and_exact_pending_event_trace():
    original_calls = []
    registry = build_registry(original_calls)
    scheduler = PortableMasonEventScheduler(registry)
    scheduler.schedule_registered_at(2, "counter.append.v1", {"label": "a"})
    scheduler.schedule_registered_at(4, "counter.append.v1", {"label": "b"}, priority=2)
    scheduler.schedule_registered_every(
        3, "counter.append.v1", {"label": "repeat"}, start_time=3, priority=1
    )
    scheduler.run_before(3)
    prefix_calls = list(original_calls)

    state = scheduler.export_state()
    restored_calls = []
    restored_registry = build_registry(restored_calls)
    restored = PortableMasonEventScheduler.from_state(state, restored_registry)

    scheduler.run_before(10)
    restored.run_before(10)
    assert original_calls == prefix_calls + restored_calls
    assert scheduler.now == restored.now == 10
    assert scheduler.export_state() == restored.export_state()


def test_export_rejects_unregistered_callable():
    registry = build_registry([])
    scheduler = PortableMasonEventScheduler(registry)
    with pytest.raises(TypeError, match="schedule_registered_at"):
        scheduler.schedule_at(2, lambda handle, tick: None)


def test_restore_rejects_duplicate_ids_and_sequences_before_returning_scheduler():
    registry = build_registry([])
    scheduler = PortableMasonEventScheduler(registry)
    scheduler.schedule_registered_at(2, "counter.append.v1", {"label": "a"})
    state = scheduler.export_state()
    duplicate = dict(state)
    duplicate["events"] = [state["events"][0], dict(state["events"][0])]
    with pytest.raises(ValueError, match="unique"):
        PortableMasonEventScheduler.from_state(duplicate, registry)


def test_restore_rejects_unknown_callback_without_partial_scheduler():
    registry = build_registry([])
    scheduler = PortableMasonEventScheduler(registry)
    scheduler.schedule_registered_at(2, "counter.append.v1", {"label": "a"})
    state = scheduler.export_state()
    changed = dict(state)
    changed["events"] = [dict(state["events"][0])]
    changed["events"][0]["callback"] = {
        "callback_id": "missing.callback",
        "schema_version": "v1",
        "payload": {},
    }
    with pytest.raises(ValueError, match="unknown callback"):
        PortableMasonEventScheduler.from_state(changed, registry)


def test_restore_rejects_invalid_counters_and_past_pending_events():
    registry = build_registry([])
    scheduler = PortableMasonEventScheduler(registry)
    scheduler.schedule_registered_at(2, "counter.append.v1", {"label": "a"})
    state = scheduler.export_state()
    invalid = dict(state)
    invalid["next_event_id"] = 1
    with pytest.raises(ValueError, match="counters"):
        PortableMasonEventScheduler.from_state(invalid, registry)
    past = dict(state)
    past["now"] = 3
    with pytest.raises(ValueError, match="precede"):
        PortableMasonEventScheduler.from_state(past, registry)


def test_reschedule_preserves_callback_binding_and_generation():
    calls = []
    registry = build_registry(calls)
    scheduler = PortableMasonEventScheduler(registry)
    handle = scheduler.schedule_registered_every(
        2, "counter.append.v1", {"label": "repeat"}, start_time=2
    )
    scheduler.reschedule(handle, 5, priority=3)
    restored = PortableMasonEventScheduler.from_state(
        scheduler.export_state(), build_registry([])
    )
    record = restored.export_state()["events"][0]
    assert record["time"] == 5
    assert record["priority"] == 3
    assert record["generation"] == 1
    assert record["interval"] == 2


def test_cancelled_event_is_not_exported():
    registry = build_registry([])
    scheduler = PortableMasonEventScheduler(registry)
    handle = scheduler.schedule_registered_at(2, "counter.append.v1", {"label": "x"})
    assert scheduler.cancel(handle)
    assert scheduler.export_state()["events"] == []


def test_portable_reference_cannot_address_native_registered_event():
    scheduler = PortableMasonEventScheduler(build_registry([]))
    scheduler.bind_run_identity("mason-run")
    native_handle = scheduler.schedule_registered_at(
        4, "counter.append.v1", {"label": "native"}
    )
    forged = PortableEventRef("mason-run", native_handle.event_id)

    with pytest.raises(ValueError, match="does not identify a portable event"):
        scheduler.cancel_portable(forged)
    with pytest.raises(ValueError, match="does not identify a portable event"):
        scheduler.reschedule_portable(forged, 8)
