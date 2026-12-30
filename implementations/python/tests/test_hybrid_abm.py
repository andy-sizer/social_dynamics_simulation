"""Contract tests for the Mesa-style hybrid ABM scheduler."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.scheduling.engines.hybrid_abm import (
    HybridABM,
    HybridContext,
)


@dataclass
class RecordingProcess:
    name: str
    stage: int
    calls: list[tuple[str, int | float, int]]

    def step(self, context: HybridContext) -> None:
        self.calls.append((self.name, context.time, context.step_index))


def test_recurring_processes_run_at_fixed_intervals_in_stage_order():
    scheduler = HybridABM(step_size=1)
    calls = []
    scheduler.register(RecordingProcess("later", 2, calls))
    scheduler.register(RecordingProcess("early-a", 1, calls))
    scheduler.register(RecordingProcess("early-b", 1, calls))

    assert scheduler.run_until(2) == 9
    assert calls == [
        ("early-a", 0, 0),
        ("early-b", 0, 0),
        ("later", 0, 0),
        ("early-a", 1, 1),
        ("early-b", 1, 1),
        ("later", 1, 1),
        ("early-a", 2, 2),
        ("early-b", 2, 2),
        ("later", 2, 2),
    ]


def test_irregular_events_interleave_with_regular_process_activations():
    scheduler = HybridABM(step_size=1)
    trace = []
    scheduler.register(RecordingProcess("regular", 0, trace))
    scheduler.schedule_at(1, lambda handle, time: trace.append(("event", time)))
    scheduler.schedule_at(1, lambda handle, time: trace.append(("at-one", time)))

    scheduler.run_until(1)

    assert trace == [
        ("regular", 0, 0),
        ("event", 1),
        ("at-one", 1),
        ("regular", 1, 1),
    ]


def test_event_priority_and_insertion_order_are_deterministic():
    scheduler = HybridABM()
    calls = []
    scheduler.schedule_at(1, lambda h, t: calls.append("priority-2"), priority=2)
    scheduler.schedule_at(1, lambda h, t: calls.append("priority-1-a"), priority=1)
    scheduler.schedule_at(1, lambda h, t: calls.append("priority-1-b"), priority=1)
    scheduler.run_until(1)
    assert calls == ["priority-1-a", "priority-1-b", "priority-2"]


def test_events_can_be_cancelled_and_rescheduled():
    scheduler = HybridABM()
    calls = []
    cancelled = scheduler.schedule_at(1, lambda h, t: calls.append("cancelled"))
    moved = scheduler.schedule_at(1, lambda h, t: calls.append(t))
    assert scheduler.cancel(cancelled) is True
    scheduler.reschedule(moved, 2)
    assert scheduler.run_until(2) == 1
    assert calls == [2]


def test_process_registration_closes_after_run_starts():
    scheduler = HybridABM()
    scheduler.run_until(0)
    with pytest.raises(RuntimeError, match="registration is closed"):
        scheduler.register(RecordingProcess("late", 0, []))


def test_invalid_step_size_is_rejected():
    with pytest.raises(ValueError, match="greater than zero"):
        HybridABM(step_size=0)
    with pytest.raises(ValueError, match="non-negative integer tick"):
        HybridABM(step_size=float("inf"))


def test_invalid_event_time_and_priority_are_rejected():
    scheduler = HybridABM()
    with pytest.raises(ValueError, match="non-negative integer tick"):
        scheduler.schedule_at(float("nan"), lambda h, t: None)
    with pytest.raises(ValueError, match="priority must be an integer"):
        scheduler.schedule_at(1, lambda h, t: None, priority=True)


def test_process_failure_is_fail_stop():
    class FailingProcess:
        name = "failure"
        stage = 0

        def step(self, context: HybridContext) -> None:
            raise LookupError("process failed")

    scheduler = HybridABM()
    scheduler.register(FailingProcess())
    with pytest.raises(LookupError, match="process failed"):
        scheduler.run_until(0)
    assert scheduler.failed is True
    with pytest.raises(RuntimeError, match="callback failure"):
        scheduler.run_until(1)


def test_event_handles_are_scoped_to_scheduler():
    first = HybridABM()
    second = HybridABM()
    handle = first.schedule_at(1, lambda h, t: None)
    second.schedule_at(2, lambda h, t: None)
    with pytest.raises(ValueError, match="belong to this scheduler"):
        second.cancel(handle)
