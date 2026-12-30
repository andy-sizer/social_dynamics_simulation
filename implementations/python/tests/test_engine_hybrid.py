"""Contract tests for the engine-level hybrid scheduler."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.scheduling.engines.engine_hybrid import (
    AdvanceContext,
    EngineHybrid,
)


@dataclass
class Recorder:
    name: str
    intervals: list[tuple[int | float, int | float]]

    def advance(self, context: AdvanceContext) -> None:
        self.intervals.append((context.start_time, context.end_time))


def test_time_advance_processes_receive_positive_intervals():
    engine = EngineHybrid(integration_step=1)
    intervals = []
    engine.register(Recorder("continuous", intervals))
    assert engine.run_until(3) == 3
    assert intervals == [(0, 1), (1, 2), (2, 3)]
    assert engine.now == 3


def test_discrete_events_split_time_advance_intervals_without_advancing_time():
    engine = EngineHybrid(integration_step=1)
    intervals = []
    trace = []
    engine.register(Recorder("continuous", intervals))
    engine.schedule_at(1, lambda handle, time: trace.append(("event", time)))
    engine.schedule_at(1, lambda handle, time: trace.append(("boundary-event", time)))

    assert engine.run_until(1) == 3
    assert intervals == [(0, 1)]
    assert trace == [("event", 1), ("boundary-event", 1)]
    assert engine.now == 1


def test_events_at_same_time_follow_priority_then_insertion_order():
    engine = EngineHybrid()
    calls = []
    engine.schedule_at(1, lambda h, t: calls.append("p2"), priority=2)
    engine.schedule_at(1, lambda h, t: calls.append("p1a"), priority=1)
    engine.schedule_at(1, lambda h, t: calls.append("p1b"), priority=1)
    engine.run_until(1)
    assert calls == ["p1a", "p1b", "p2"]


def test_event_scheduled_at_current_time_executes_without_time_advance():
    engine = EngineHybrid()
    calls = []
    engine.schedule_at(0, lambda h, t: calls.append(engine.now))
    assert engine.run_until(1) == 1
    assert calls == [0]


def test_events_can_be_cancelled_and_rescheduled():
    engine = EngineHybrid()
    calls = []
    cancelled = engine.schedule_at(1, lambda h, t: calls.append("cancelled"))
    moved = engine.schedule_at(1, lambda h, t: calls.append(t))
    assert engine.cancel(cancelled) is True
    engine.reschedule(moved, 2)
    assert engine.run_until(2) == 1
    assert calls == [2]


def test_time_advance_processes_run_in_registration_order():
    engine = EngineHybrid()
    trace = []

    class First:
        name = "first"

        def advance(self, context):
            trace.append("first")

    class Second:
        name = "second"

        def advance(self, context):
            trace.append("second")

    engine.register(First())
    engine.register(Second())
    assert engine.run_until(1) == 2
    assert trace == ["first", "second"]


def test_registration_closes_after_run_begins():
    engine = EngineHybrid()
    engine.run_until(0)
    with pytest.raises(RuntimeError, match="registration is closed"):
        engine.register(Recorder("late", []))


def test_invalid_step_size_and_time_are_rejected():
    with pytest.raises(ValueError, match="greater than zero"):
        EngineHybrid(integration_step=0)
    engine = EngineHybrid()
    with pytest.raises(ValueError, match="non-negative integer tick"):
        engine.schedule_at(float("nan"), lambda h, t: None)


def test_process_failure_is_fail_stop():
    class Failing:
        name = "failure"

        def advance(self, context):
            raise LookupError("advance failed")

    engine = EngineHybrid()
    engine.register(Failing())
    with pytest.raises(LookupError, match="advance failed"):
        engine.run_until(1)
    assert engine.failed is True
    with pytest.raises(RuntimeError, match="after process or event failure"):
        engine.run_until(2)


def test_time_advance_process_cannot_schedule_event_inside_interval_already_being_advanced():
    engine = EngineHybrid()

    class SchedulingProcess:
        name = "scheduler"

        def advance(self, context):
            engine.schedule_at(context.start_time, lambda handle, time: None)

    engine.register(SchedulingProcess())
    with pytest.raises(ValueError, match="active advancement endpoint"):
        engine.run_until(1)
    assert engine.failed is True
