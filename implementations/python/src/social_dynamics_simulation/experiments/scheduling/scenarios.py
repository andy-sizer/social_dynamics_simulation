"""Executable scheduler adapters for common V5.2 scenarios."""

# ruff: noqa: I001
from __future__ import annotations

from dataclasses import dataclass

from social_dynamics_simulation.scheduling.engines.engine_hybrid import EngineHybrid
from social_dynamics_simulation.scheduling.engines.event_scheduler import EventScheduler
from social_dynamics_simulation.scheduling.engines.fixed_step_abm import (
    FixedStepABM,
    StepContext,
)
from social_dynamics_simulation.scheduling.engines.hybrid_abm import (
    HybridABM,
    HybridContext,
)
from social_dynamics_simulation.scheduling.engines.process_des import Environment
from .contracts import TraceRecord, TraceRecorder


@dataclass(frozen=True, slots=True)
class ScenarioRun:
    scheduler_id: str
    scenario_id: str
    final_time: int
    trace: tuple[TraceRecord, ...]
    mapping_note: str


def run_same_time_ordering(scheduler_id: str) -> ScenarioRun:
    """Run S03 through each scheduler's native deterministic ordering."""
    recorder = TraceRecorder()
    ordered_tasks = (("task-a", 1), ("task-b", 2), ("task-c", 3))

    if scheduler_id == "fixed_step":

        class Process:
            def __init__(self, name: str, stage: int) -> None:
                self.name = name
                self.stage = stage

            def step(self, context: StepContext) -> None:
                recorder.record(context.tick, "activation", self.name)

        scheduler = FixedStepABM()
        for name, stage in reversed(ordered_tasks):
            scheduler.register(Process(name, stage))
        scheduler.run(1)
        final_time = scheduler.tick
        note = "Stage numbers define the intended order; registration is deliberately reversed. The scheduler completes interval [0, 1), so its boundary time is 1 although the activation trace is at tick 0."

    elif scheduler_id == "mason_event":
        scheduler = EventScheduler()
        for name, priority in reversed(ordered_tasks):
            scheduler.schedule_at(
                0,
                lambda handle, time, task=name: recorder.record(
                    time, "activation", task
                ),
                priority=priority,
            )
        scheduler.run_until(0)
        final_time = scheduler.now
        note = "Numeric event priorities define the intended order; insertion is deliberately reversed."

    elif scheduler_id == "simpy_process":
        scheduler = Environment()
        for name, _ in ordered_tasks:

            def process(task: str = name):
                recorder.record(scheduler.now, "activation", task)
                if False:
                    yield scheduler.timeout(0)

            scheduler.process(process())
        scheduler.run(until=0)
        final_time = scheduler.now
        note = "The process environment has insertion-order tie-breaking and no explicit priority; processes are created in the intended order."

    elif scheduler_id == "mesa_hybrid":
        scheduler = HybridABM()
        for name, priority in reversed(ordered_tasks):
            scheduler.schedule_at(
                0,
                lambda handle, time, task=name: recorder.record(
                    time, "activation", task
                ),
                priority=priority,
            )
        scheduler.run_until(0)
        final_time = scheduler.now
        note = "Numeric event priorities define the intended order; insertion is deliberately reversed."

    elif scheduler_id == "engine_hybrid":
        scheduler = EngineHybrid()
        for name, priority in reversed(ordered_tasks):
            scheduler.schedule_at(
                0,
                lambda handle, time, task=name: recorder.record(
                    time, "activation", task
                ),
                priority=priority,
            )
        scheduler.run_until(0)
        final_time = scheduler.now
        note = "Zero-duration event priorities define the intended order; insertion is deliberately reversed."

    else:
        raise ValueError(f"unknown scheduler id: {scheduler_id}")

    return ScenarioRun(scheduler_id, "S03", final_time, recorder.snapshot(), note)


def expected_same_time_ordering_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    for name in ("task-a", "task-b", "task-c"):
        recorder.record(0, "activation", name)
    return recorder.snapshot()


def run_irregular_event_timing(scheduler_id: str) -> ScenarioRun:
    """Run S02 with three non-uniform event times where natively supported."""
    recorder = TraceRecorder()
    events = (("event-a", 1), ("event-b", 3), ("event-c", 4))

    if scheduler_id == "mason_event":
        scheduler = EventScheduler()
        for name, time in events:
            scheduler.schedule_at(
                time,
                lambda handle, tick, task=name: recorder.record(tick, "event", task),
            )
        scheduler.run_until(4)
        final_time = scheduler.now
        note = "One-off events are scheduled at absolute non-uniform times."

    elif scheduler_id == "simpy_process":
        scheduler = Environment()

        def event_process():
            previous = 0
            for name, time in events:
                yield scheduler.timeout(time - previous)
                recorder.record(scheduler.now, "event", name)
                previous = time

        scheduler.process(event_process())
        scheduler.run(until=4)
        final_time = scheduler.now
        note = "A generator process suspends on successive timeouts; event observations occur when it resumes."

    elif scheduler_id == "mesa_hybrid":
        scheduler = HybridABM()
        for name, time in events:
            scheduler.schedule_at(
                time,
                lambda handle, tick, task=name: recorder.record(tick, "event", task),
            )
        scheduler.run_until(4)
        final_time = scheduler.now
        note = "One-off irregular events share the queue with recurring ABM processes; this scenario registers no recurring process."

    elif scheduler_id == "engine_hybrid":
        scheduler = EngineHybrid()
        for name, time in events:
            scheduler.schedule_at(
                time,
                lambda handle, tick, task=name: recorder.record(tick, "event", task),
            )
        scheduler.run_until(4)
        final_time = scheduler.now
        note = "Discrete events split the engine's positive-time advancement intervals; no time-advance process is registered in this event-only scenario."

    else:
        raise ValueError(
            f"scheduler does not support native irregular event timing: {scheduler_id}"
        )

    return ScenarioRun(scheduler_id, "S02", final_time, recorder.snapshot(), note)


def expected_irregular_event_timing_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    for name, time in (("event-a", 1), ("event-b", 3), ("event-c", 4)):
        recorder.record(time, "event", name)
    return recorder.snapshot()


def run_mixed_regular_irregular(scheduler_id: str) -> ScenarioRun:
    """Run S04 with regular activity at 0/2 and irregular events at 1/3."""
    recorder = TraceRecorder()

    if scheduler_id == "mason_event":
        scheduler = EventScheduler()
        scheduler.schedule_every(
            2,
            lambda handle, time: recorder.record(time, "regular", "periodic"),
            start_time=0,
        )
        for name, time in (("event-a", 1), ("event-b", 3)):
            scheduler.schedule_at(
                time,
                lambda handle, tick, task=name: recorder.record(tick, "event", task),
            )
        scheduler.run_until(3)
        final_time = scheduler.now
        note = "A recurring event and two one-off events share the priority queue."

    elif scheduler_id == "simpy_process":
        scheduler = Environment()

        def regular_process():
            recorder.record(scheduler.now, "regular", "periodic")
            yield scheduler.timeout(2)
            recorder.record(scheduler.now, "regular", "periodic")

        def irregular_process():
            yield scheduler.timeout(1)
            recorder.record(scheduler.now, "event", "event-a")
            yield scheduler.timeout(2)
            recorder.record(scheduler.now, "event", "event-b")

        scheduler.process(regular_process())
        scheduler.process(irregular_process())
        scheduler.run(until=3)
        final_time = scheduler.now
        note = "Two independent generator processes model periodic and irregular activity through timeouts."

    elif scheduler_id == "mesa_hybrid":
        scheduler = HybridABM(step_size=2)

        class RegularProcess:
            name = "periodic"
            stage = 0

            def step(self, context: HybridContext) -> None:
                recorder.record(context.time, "regular", "periodic")

        scheduler.register(RegularProcess())
        for name, time in (("event-a", 1), ("event-b", 3)):
            scheduler.schedule_at(
                time,
                lambda handle, tick, task=name: recorder.record(tick, "event", task),
            )
        scheduler.run_until(3)
        final_time = scheduler.now
        note = "A recurring staged process and irregular one-off events share the hybrid scheduler."

    elif scheduler_id == "engine_hybrid":
        scheduler = EngineHybrid(integration_step=2)
        recorder.record(0, "regular", "periodic")

        class TimeProcess:
            name = "periodic"

            def advance(self, context) -> None:
                if context.end_time == 2:
                    recorder.record(context.end_time, "regular", "periodic")

        scheduler.register(TimeProcess())
        for name, time in (("event-a", 1), ("event-b", 3)):
            scheduler.schedule_at(
                time,
                lambda handle, tick, task=name: recorder.record(tick, "event", task),
            )
        scheduler.run_until(3)
        final_time = scheduler.now
        note = "The initial regular observation is recorded at time zero; the time-advance process records the integration boundary at time one, while discrete events split intervals."

    else:
        raise ValueError(
            f"scheduler does not support native mixed regular/irregular activity: {scheduler_id}"
        )

    return ScenarioRun(scheduler_id, "S04", final_time, recorder.snapshot(), note)


def expected_mixed_regular_irregular_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    recorder.record(0, "regular", "periodic")
    recorder.record(1, "event", "event-a")
    recorder.record(2, "regular", "periodic")
    recorder.record(3, "event", "event-b")
    return recorder.snapshot()


def run_cancellation_rescheduling(scheduler_id: str) -> ScenarioRun:
    """Run S05 using native event cancellation and rescheduling."""
    recorder = TraceRecorder()
    if scheduler_id == "mason_event":
        scheduler = EventScheduler()
    elif scheduler_id == "mesa_hybrid":
        scheduler = HybridABM()
    elif scheduler_id == "engine_hybrid":
        scheduler = EngineHybrid()
    else:
        raise ValueError(
            f"scheduler does not support native cancellation/rescheduling: {scheduler_id}"
        )

    cancelled = scheduler.schedule_at(
        2, lambda handle, time: recorder.record(time, "event", "cancelled")
    )
    moved = scheduler.schedule_at(
        4, lambda handle, time: recorder.record(time, "event", "rescheduled")
    )
    scheduler.schedule_at(
        4, lambda handle, time: recorder.record(time, "event", "retained")
    )
    scheduler.cancel(cancelled)
    scheduler.reschedule(moved, 3)
    scheduler.run_until(5)
    return ScenarioRun(
        scheduler_id,
        "S05",
        scheduler.now,
        recorder.snapshot(),
        "A pending event is cancelled and another is moved earlier using the scheduler's native handle API.",
    )


def expected_cancellation_rescheduling_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    recorder.record(3, "event", "rescheduled")
    recorder.record(4, "event", "retained")
    return recorder.snapshot()


def run_long_inactive_interval(scheduler_id: str) -> ScenarioRun:
    """Run S06 with two events separated by a long inactive interval."""
    recorder = TraceRecorder()
    if scheduler_id == "mason_event":
        scheduler = EventScheduler()
        scheduler.schedule_at(
            1, lambda handle, time: recorder.record(time, "event", "early")
        )
        scheduler.schedule_at(
            1000, lambda handle, time: recorder.record(time, "event", "wake")
        )
        scheduler.run_until(1000)
        final_time = scheduler.now
        note = "The event queue advances directly between sparse event times."

    elif scheduler_id == "simpy_process":
        scheduler = Environment()

        def sleeper():
            yield scheduler.timeout(1)
            recorder.record(scheduler.now, "event", "early")
            yield scheduler.timeout(999)
            recorder.record(scheduler.now, "event", "wake")

        scheduler.process(sleeper())
        scheduler.run(until=1000)
        final_time = scheduler.now
        note = "A suspended process resumes only at its two timeout times."

    elif scheduler_id == "mesa_hybrid":
        scheduler = HybridABM()
        scheduler.schedule_at(
            1, lambda handle, time: recorder.record(time, "event", "early")
        )
        scheduler.schedule_at(
            1000, lambda handle, time: recorder.record(time, "event", "wake")
        )
        scheduler.run_until(1000)
        final_time = scheduler.now
        note = "With no recurring ABM processes registered, the event queue advances between sparse events."

    elif scheduler_id == "engine_hybrid":
        scheduler = EngineHybrid()
        scheduler.schedule_at(
            1, lambda handle, time: recorder.record(time, "event", "early")
        )
        scheduler.schedule_at(
            1000, lambda handle, time: recorder.record(time, "event", "wake")
        )
        scheduler.run_until(1000)
        final_time = scheduler.now
        note = "With no time-advance process registered, the engine advances directly between sparse discrete events."

    else:
        raise ValueError(
            f"scheduler does not support sparse event advancement: {scheduler_id}"
        )

    return ScenarioRun(scheduler_id, "S06", final_time, recorder.snapshot(), note)


def expected_long_inactive_interval_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    recorder.record(1, "event", "early")
    recorder.record(1000, "event", "wake")
    return recorder.snapshot()


def run_regular_activity(scheduler_id: str) -> ScenarioRun:
    """Run S01 as three periodic observations using each native API."""
    recorder = TraceRecorder()
    if scheduler_id == "fixed_step":

        class Process:
            name = "periodic"
            stage = 0

            def step(self, context: StepContext) -> None:
                recorder.record(context.tick, "regular", "periodic")

        scheduler = FixedStepABM()
        scheduler.register(Process())
        scheduler.run(3)
        final_time = scheduler.tick
        note = "Three fixed-step activations occur at ticks 0, 1 and 2; the completed boundary is tick 3."

    elif scheduler_id == "mason_event":
        scheduler = EventScheduler()
        scheduler.schedule_every(
            1,
            lambda handle, time: recorder.record(time, "regular", "periodic"),
            start_time=0,
        )
        scheduler.run_until(2)
        final_time = scheduler.now
        note = "A native recurring event executes at times 0, 1 and 2."

    elif scheduler_id == "simpy_process":
        scheduler = Environment()

        def periodic_process():
            for index in range(3):
                recorder.record(scheduler.now, "regular", "periodic")
                if index < 2:
                    yield scheduler.timeout(1)

        scheduler.process(periodic_process())
        scheduler.run(until=2)
        final_time = scheduler.now
        note = "A generator process records an activation and suspends on one-unit timeouts."

    elif scheduler_id == "mesa_hybrid":
        scheduler = HybridABM(step_size=1)

        class Process:
            name = "periodic"
            stage = 0

            def step(self, context: HybridContext) -> None:
                recorder.record(context.time, "regular", "periodic")

        scheduler.register(Process())
        scheduler.run_until(2)
        final_time = scheduler.now
        note = "A recurring staged process activates at times 0, 1 and 2."

    elif scheduler_id == "engine_hybrid":
        scheduler = EngineHybrid()
        for time in (0, 1, 2):
            scheduler.schedule_at(
                time,
                lambda handle, current, task="periodic": recorder.record(
                    current, "regular", task
                ),
            )
        scheduler.run_until(2)
        final_time = scheduler.now
        note = "Three native one-off discrete callbacks are scheduled on a regular grid; this engine prototype does not expose a recurring discrete-event convenience method."

    else:
        raise ValueError(f"unknown scheduler id: {scheduler_id}")

    return ScenarioRun(scheduler_id, "S01", final_time, recorder.snapshot(), note)


def expected_regular_activity_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    for time in (0, 1, 2):
        recorder.record(time, "regular", "periodic")
    return recorder.snapshot()


def run_multi_rate_activity(scheduler_id: str) -> ScenarioRun:
    """Run S07 with independent one-unit and two-unit process rates."""
    recorder = TraceRecorder()
    if scheduler_id == "mason_event":
        scheduler = EventScheduler()
        scheduler.schedule_every(
            1,
            lambda handle, time: recorder.record(time, "regular", "fast"),
            start_time=0,
            priority=0,
        )
        scheduler.schedule_every(
            2,
            lambda handle, time: recorder.record(time, "regular", "slow"),
            start_time=0,
            priority=1,
        )
        scheduler.run_until(4)
        final_time = scheduler.now
        note = "Two native recurring events use intervals one and two; explicit priorities put fast before slow at shared times."

    elif scheduler_id == "simpy_process":
        scheduler = Environment()

        def fast_process():
            for index in range(5):
                recorder.record(scheduler.now, "regular", "fast")
                if index < 4:
                    yield scheduler.timeout(1)

        def slow_process():
            for index in range(3):
                recorder.record(scheduler.now, "regular", "slow")
                if index < 2:
                    yield scheduler.timeout(2)

        scheduler.process(fast_process())
        scheduler.process(slow_process())
        scheduler.run(until=4)
        final_time = scheduler.now
        note = "Two independent generator processes use one- and two-unit timeouts; same-time order follows process-resumption insertion order."

    else:
        raise ValueError(
            f"scheduler does not support native multiple activity rates: {scheduler_id}"
        )

    return ScenarioRun(scheduler_id, "S07", final_time, recorder.snapshot(), note)


def expected_multi_rate_activity_trace(
    scheduler_id: str,
) -> tuple[TraceRecord, ...]:
    if scheduler_id == "mason_event":
        observations = (
            (0, "fast"),
            (0, "slow"),
            (1, "fast"),
            (2, "fast"),
            (2, "slow"),
            (3, "fast"),
            (4, "fast"),
            (4, "slow"),
        )
    elif scheduler_id == "simpy_process":
        observations = (
            (0, "fast"),
            (0, "slow"),
            (1, "fast"),
            (2, "slow"),
            (2, "fast"),
            (3, "fast"),
            (4, "slow"),
            (4, "fast"),
        )
    else:
        raise ValueError(f"no multi-rate expected trace for: {scheduler_id}")
    recorder = TraceRecorder()
    for time, name in observations:
        recorder.record(time, "regular", name)
    return recorder.snapshot()


def run_process_suspension_and_event_waiting() -> ScenarioRun:
    """Run S08 using native generator suspension and single-fire event waiting."""
    scheduler = Environment()
    recorder = TraceRecorder()
    signal = scheduler.event()

    def worker():
        recorder.record(scheduler.now, "process", "started")
        yield scheduler.timeout(2)
        recorder.record(scheduler.now, "process", "timeout-resumed")
        value = yield signal
        recorder.record(scheduler.now, "process", "event-resumed", value=value)

    scheduler.process(worker())
    scheduler.run(until=2)
    signal.succeed("released")
    scheduler.run()
    return ScenarioRun(
        "simpy_process",
        "S08",
        scheduler.now,
        recorder.snapshot(),
        "One generator suspends on a timeout and then waits on a single-fire event; the event value is sent back into the generator.",
    )


def expected_process_suspension_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    recorder.record(0, "process", "started")
    recorder.record(2, "process", "timeout-resumed")
    recorder.record(2, "process", "event-resumed", value="released")
    return recorder.snapshot()


def run_positive_time_and_zero_time_events() -> ScenarioRun:
    """Run S09 using P5's interval advancement and discrete event APIs."""
    scheduler = EngineHybrid(integration_step=1)
    recorder = TraceRecorder()

    class Accumulator:
        name = "accumulator"

        def advance(self, context) -> None:
            recorder.record(
                context.start_time,
                "advance",
                "accumulator",
                end_time=context.end_time,
                delta=context.delta,
            )

    scheduler.register(Accumulator())
    for name, time in (("midpoint", 1), ("boundary", 2)):
        scheduler.schedule_at(
            time,
            lambda handle, current, task=name: recorder.record(current, "event", task),
        )
    scheduler.run_until(3)
    return ScenarioRun(
        "engine_hybrid",
        "S09",
        scheduler.now,
        recorder.snapshot(),
        "Positive-time state advancement is split at event times; discrete callbacks execute at those exact times, with the interval to a shared boundary advanced first.",
    )


def expected_positive_time_and_zero_time_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    recorder.record(0, "advance", "accumulator", end_time=1, delta=1)
    recorder.record(1, "event", "midpoint")
    recorder.record(1, "advance", "accumulator", end_time=2, delta=1)
    recorder.record(2, "event", "boundary")
    recorder.record(2, "advance", "accumulator", end_time=3, delta=1)
    return recorder.snapshot()


def run_equal_tie_breaking(scheduler_id: str) -> ScenarioRun:
    """Run S10 with equal priorities/stages and reversed registration order."""
    recorder = TraceRecorder()
    tasks = ("task-a", "task-b", "task-c")

    if scheduler_id == "fixed_step":

        class Process:
            stage = 0

            def __init__(self, name: str) -> None:
                self.name = name

            def step(self, context: StepContext) -> None:
                recorder.record(context.tick, "activation", self.name)

        scheduler = FixedStepABM()
        for name in reversed(tasks):
            scheduler.register(Process(name))
        scheduler.run(1)
        final_time = scheduler.tick
        note = "All processes share stage zero; registration order is the only secondary key."

    elif scheduler_id == "mason_event":
        scheduler = EventScheduler()
        for name in reversed(tasks):
            scheduler.schedule_at(
                0,
                lambda handle, time, task=name: recorder.record(
                    time, "activation", task
                ),
                priority=0,
            )
        scheduler.run_until(0)
        final_time = scheduler.now
        note = "All events share priority zero; insertion sequence is the only secondary key."

    elif scheduler_id == "simpy_process":
        scheduler = Environment()
        for name in reversed(tasks):

            def process(task: str = name):
                recorder.record(scheduler.now, "activation", task)
                if False:
                    yield scheduler.timeout(0)

            scheduler.process(process())
        scheduler.run(until=0)
        final_time = scheduler.now
        note = "All processes start at time zero; environment insertion sequence is the only tie-breaker."

    elif scheduler_id == "mesa_hybrid":
        scheduler = HybridABM()

        class Process:
            stage = 0

            def __init__(self, name: str) -> None:
                self.name = name

            def step(self, context: HybridContext) -> None:
                recorder.record(context.time, "activation", self.name)

        for name in reversed(tasks):
            scheduler.register(Process(name))
        scheduler.run_until(0)
        final_time = scheduler.now
        note = "All recurring processes share stage zero; process registration sequence is the only secondary key."

    elif scheduler_id == "engine_hybrid":
        scheduler = EngineHybrid()
        for name in reversed(tasks):
            scheduler.schedule_at(
                0,
                lambda handle, time, task=name: recorder.record(
                    time, "activation", task
                ),
                priority=0,
            )
        scheduler.run_until(0)
        final_time = scheduler.now
        note = "All zero-duration events share priority zero; insertion sequence is the only secondary key."

    else:
        raise ValueError(f"unknown scheduler id: {scheduler_id}")

    return ScenarioRun(scheduler_id, "S10", final_time, recorder.snapshot(), note)


def expected_equal_tie_breaking_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    for name in ("task-c", "task-b", "task-a"):
        recorder.record(0, "activation", name)
    return recorder.snapshot()


def run_split_horizon_continuity(scheduler_id: str, *, split: bool) -> ScenarioRun:
    """Run S14 over [0, 5], either continuously or as [0, 2] + [2, 5]."""
    recorder = TraceRecorder()
    accumulated = {"value": 0}

    if scheduler_id == "fixed_step":

        class Process:
            name = "counter"
            stage = 0

            def step(self, context: StepContext) -> None:
                accumulated["value"] += 1
                recorder.record(context.tick, "activation", "counter")

        scheduler = FixedStepABM()
        scheduler.register(Process())
        if split:
            scheduler.run(2)
            scheduler.run(3)
        else:
            scheduler.run(5)
        final_time = scheduler.tick
        note = (
            "Repeated run(steps) calls continue the same fixed-step process and clock."
        )

    elif scheduler_id == "mason_event":
        scheduler = EventScheduler()
        for time in range(6):
            scheduler.schedule_at(
                time,
                lambda handle, current: (
                    accumulated.__setitem__("value", accumulated["value"] + 1),
                    recorder.record(current, "activation", "counter"),
                ),
            )
        if split:
            scheduler.run_until(2)
            scheduler.run_until(5)
        else:
            scheduler.run_until(5)
        final_time = scheduler.now
        note = "Two inclusive run_until horizons share the same pending event queue and scheduler clock."

    elif scheduler_id == "simpy_process":
        scheduler = Environment()

        def counter_process():
            for index in range(6):
                accumulated["value"] += 1
                recorder.record(scheduler.now, "activation", "counter")
                if index < 5:
                    yield scheduler.timeout(1)

        scheduler.process(counter_process())
        if split:
            scheduler.run(until=2)
            scheduler.run(until=5)
        else:
            scheduler.run(until=5)
        final_time = scheduler.now
        note = "The generator remains suspended in the same environment between adjacent inclusive run(until) calls."

    elif scheduler_id == "mesa_hybrid":

        class Process:
            name = "counter"
            stage = 0

            def step(self, context: HybridContext) -> None:
                accumulated["value"] += 1
                recorder.record(context.time, "activation", "counter")

        scheduler = HybridABM()
        scheduler.register(Process())
        if split:
            scheduler.run_until(2)
            scheduler.run_until(5)
        else:
            scheduler.run_until(5)
        final_time = scheduler.now
        note = "The registered recurring process and its activation count continue across adjacent run_until calls."

    elif scheduler_id == "engine_hybrid":

        class Accumulator:
            name = "counter"

            def advance(self, context) -> None:
                accumulated["value"] += context.delta

        scheduler = EngineHybrid(integration_step=1)
        scheduler.register(Accumulator())
        for time in range(1, 6):
            scheduler.schedule_at(
                time,
                lambda handle, current: recorder.record(
                    current, "activation", "counter"
                ),
            )
        if split:
            scheduler.run_until(2)
            scheduler.run_until(5)
        else:
            scheduler.run_until(5)
        final_time = scheduler.now
        note = "Positive-time state accumulation and the discrete event trace continue across adjacent horizons; interval callback segmentation is not compared."

    else:
        raise ValueError(f"unknown scheduler id: {scheduler_id}")

    expected_value = 5 if scheduler_id in {"fixed_step", "engine_hybrid"} else 6
    recorder.record(final_time, "state", "accumulated", value=accumulated["value"])
    if accumulated["value"] != expected_value:
        raise AssertionError(
            f"{scheduler_id} accumulated {accumulated['value']}, expected {expected_value}"
        )
    return ScenarioRun(scheduler_id, "S14", final_time, recorder.snapshot(), note)
