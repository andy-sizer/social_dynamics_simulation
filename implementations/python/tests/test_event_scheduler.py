"""Contract tests for the deterministic event scheduler prototype."""

import pytest

from event_scheduler import EventScheduler


def test_events_execute_by_time_priority_and_insertion_order():
    scheduler = EventScheduler()
    calls = []
    scheduler.schedule_at(3, lambda handle, time: calls.append(("later", time)))
    scheduler.schedule_at(
        1, lambda handle, time: calls.append(("priority-2", time)), priority=2
    )
    scheduler.schedule_at(
        1, lambda handle, time: calls.append(("priority-1-a", time)), priority=1
    )
    scheduler.schedule_at(
        1, lambda handle, time: calls.append(("priority-1-b", time)), priority=1
    )
    assert scheduler.run_until(3) == 4
    assert calls == [
        ("priority-1-a", 1),
        ("priority-1-b", 1),
        ("priority-2", 1),
        ("later", 3),
    ]
    assert scheduler.now == 3
    assert scheduler.pending_count == 0


def test_run_horizon_is_inclusive_and_clock_advances_when_no_event_is_due():
    scheduler = EventScheduler()
    calls = []
    scheduler.schedule_at(2, lambda handle, time: calls.append(time))
    assert scheduler.run_until(1) == 0
    assert scheduler.now == 1
    assert scheduler.run_until(2) == 1
    assert calls == [2]


def test_same_time_child_event_executes_in_current_run():
    scheduler = EventScheduler()
    calls = []

    def first(handle, time):
        calls.append("first")
        scheduler.schedule_at(time, lambda h, t: calls.append("child"))

    scheduler.schedule_at(1, first)
    assert scheduler.run_until(1) == 2
    assert calls == ["first", "child"]


def test_cancel_is_idempotent_and_removes_pending_event():
    scheduler = EventScheduler()
    calls = []
    handle = scheduler.schedule_at(2, lambda h, t: calls.append(t))
    assert scheduler.cancel(handle) is True
    assert scheduler.cancel(handle) is False
    assert scheduler.pending_count == 0
    assert scheduler.run_until(3) == 0
    assert calls == []


def test_reschedule_invalidates_old_heap_entry():
    scheduler = EventScheduler()
    calls = []
    handle = scheduler.schedule_at(2, lambda h, t: calls.append(t))
    scheduler.reschedule(handle, 4, priority=3)
    assert scheduler.pending_count == 1
    assert scheduler.run_until(3) == 0
    assert scheduler.run_until(4) == 1
    assert calls == [4]


def test_recurring_event_fixed_rate_and_cancellation():
    scheduler = EventScheduler()
    calls = []
    handle = scheduler.schedule_every(2, lambda h, t: calls.append(t), start_time=1)
    assert scheduler.run_until(6) == 3
    assert calls == [1, 3, 5]
    assert scheduler.cancel(handle) is True
    assert scheduler.run_until(10) == 0


def test_recurring_callback_can_reschedule_itself():
    scheduler = EventScheduler()
    calls = []

    def callback(handle, time):
        calls.append(time)
        if time == 1:
            scheduler.reschedule(handle, 5)

    handle = scheduler.schedule_every(2, callback, start_time=1)
    assert scheduler.run_until(6) == 2
    assert calls == [1, 5]
    assert scheduler.pending_count == 1
    assert scheduler.run_until(7) == 1
    assert calls == [1, 5, 7]
    assert scheduler.pending_count == 1
    assert scheduler.cancel(handle) is True


def test_callback_can_cancel_itself():
    scheduler = EventScheduler()
    calls = []

    def callback(handle, time):
        calls.append(time)
        scheduler.cancel(handle)

    scheduler.schedule_every(1, callback)
    assert scheduler.run_until(4) == 1
    assert calls == [1]
    assert scheduler.pending_count == 0


@pytest.mark.parametrize("time", [True, float("inf"), float("nan"), "2"])
def test_invalid_event_times_are_rejected(time):
    with pytest.raises(ValueError, match="non-negative integer tick"):
        EventScheduler().schedule_at(time, lambda handle, tick: None)


@pytest.mark.parametrize("interval", [0, -1, True, float("inf")])
def test_invalid_recurring_intervals_are_rejected(interval):
    with pytest.raises(ValueError):
        EventScheduler().schedule_every(interval, lambda handle, tick: None)


def test_past_scheduling_and_backward_run_are_rejected():
    scheduler = EventScheduler()
    scheduler.run_until(3)
    with pytest.raises(ValueError, match="earlier than current time"):
        scheduler.schedule_at(2, lambda handle, time: None)
    with pytest.raises(ValueError, match="earlier than current time"):
        scheduler.run_until(2)


def test_rescheduling_inactive_handle_raises_key_error():
    scheduler = EventScheduler()
    handle = scheduler.schedule_at(2, lambda h, t: None)
    scheduler.cancel(handle)
    with pytest.raises(KeyError, match="not active"):
        scheduler.reschedule(handle, 3)


def test_callback_failure_is_fail_stop():
    scheduler = EventScheduler()

    def fail(handle, time):
        raise LookupError("event failed")

    scheduler.schedule_at(1, fail)
    with pytest.raises(LookupError, match="event failed"):
        scheduler.run_until(2)
    assert scheduler.failed is True
    assert scheduler.now == 1
    with pytest.raises(RuntimeError, match="callback failure"):
        scheduler.run_until(3)


def test_reentrant_run_is_rejected_and_fails_current_run():
    scheduler = EventScheduler()

    def reenter(handle, time):
        scheduler.run_until(time)

    scheduler.schedule_at(1, reenter)
    with pytest.raises(RuntimeError, match="not re-entrant"):
        scheduler.run_until(1)
    assert scheduler.failed is True


def test_large_integer_model_times_are_supported_without_float_overflow():
    scheduler = EventScheduler()
    large_time = 10**400
    calls = []
    scheduler.schedule_at(large_time, lambda handle, time: calls.append(time))
    assert scheduler.run_until(large_time) == 1
    assert calls == [large_time]



class CheckpointableCallback:
    checkpoint_callback_id = "record-event"
    checkpoint_state_schema_version = "record-event-v1"

    def __init__(self, calls, label):
        self.calls = calls
        self.label = label

    def __call__(self, handle, time):
        self.calls.append((self.label, time))

    def export_checkpoint_state(self):
        return {"label": self.label}


def test_checkpoint_restore_preserves_pending_order_reschedule_and_shared_callback():
    calls = []
    callback = CheckpointableCallback(calls, "shared")
    scheduler = EventScheduler()
    first = scheduler.schedule_at(2, callback, priority=1)
    scheduler.schedule_at(3, callback, priority=2)
    scheduler.reschedule(first, 4, priority=0)
    scheduler.run_before(2)

    payload = scheduler.export_checkpoint_state()
    assert len(payload["callbacks"]) == 1
    assert scheduler.now == 2
    scheduler.run_before(5)
    expected_calls = list(calls)

    restored_calls = []
    restored = EventScheduler()

    def resolve(callback_id, schema_version, state):
        assert callback_id == "record-event"
        assert schema_version == "record-event-v1"
        return CheckpointableCallback(restored_calls, state["label"])

    restored.restore_checkpoint_state(payload, resolve)
    assert restored.now == 2
    assert restored.pending_count == 2
    assert restored.run_before(5) == 2
    assert restored_calls == expected_calls == [("shared", 3), ("shared", 4)]
    assert restored.now == 5


def test_checkpoint_export_rejects_opaque_callbacks():
    scheduler = EventScheduler()
    scheduler.schedule_at(1, lambda handle, time: None)

    with pytest.raises(NotImplementedError, match="checkpoint callback protocol"):
        scheduler.export_checkpoint_state()


def test_checkpoint_restore_rejects_callback_schema_mismatch():
    calls = []
    scheduler = EventScheduler()
    scheduler.schedule_at(1, CheckpointableCallback(calls, "x"))
    payload = scheduler.export_checkpoint_state()

    class WrongCallback(CheckpointableCallback):
        checkpoint_state_schema_version = "wrong-v2"

    with pytest.raises(ValueError, match="incompatible callback"):
        EventScheduler().restore_checkpoint_state(
            payload,
            lambda callback_id, schema, state: WrongCallback(calls, state["label"]),
        )


def test_event_handle_cannot_be_used_with_another_scheduler():
    first = EventScheduler()
    second = EventScheduler()
    handle = first.schedule_at(2, lambda event_handle, time: None)
    second.schedule_at(3, lambda event_handle, time: None)

    with pytest.raises(ValueError, match="belong to this scheduler"):
        second.cancel(handle)
    with pytest.raises(ValueError, match="belong to this scheduler"):
        second.reschedule(handle, 4)


def test_event_handle_from_another_scheduler_is_rejected():
    first = EventScheduler()
    second = EventScheduler()
    handle = first.schedule_at(2, lambda h, t: None)

    with pytest.raises(ValueError, match="belong to this scheduler"):
        second.cancel(handle)
    with pytest.raises(ValueError, match="belong to this scheduler"):
        second.reschedule(handle, 3)
