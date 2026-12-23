"""Executable scheduler adapters for common V3.0.2 scenarios."""

# ruff: noqa: I001
from __future__ import annotations

from dataclasses import dataclass

from engine_hybrid import EngineHybrid
from event_scheduler import EventScheduler
from fixed_step_abm import FixedStepABM, StepContext
from hybrid_abm import HybridABM
from process_des import Environment
from scheduler_experiment import TraceRecord, TraceRecorder


@dataclass(frozen=True, slots=True)
class ScenarioRun:
    scheduler_id: str
    scenario_id: str
    final_time: int | float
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
                0, lambda handle, time, task=name: recorder.record(
                    time, "activation", task
                ), priority=priority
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
                0, lambda handle, time, task=name: recorder.record(
                    time, "activation", task
                ), priority=priority
            )
        scheduler.run_until(0)
        final_time = scheduler.now
        note = "Numeric event priorities define the intended order; insertion is deliberately reversed."

    elif scheduler_id == "engine_hybrid":
        scheduler = EngineHybrid()
        for name, priority in reversed(ordered_tasks):
            scheduler.schedule_at(
                0, lambda handle, time, task=name: recorder.record(
                    time, "activation", task
                ), priority=priority
            )
        scheduler.run_until(0)
        final_time = scheduler.now
        note = "Zero-duration event priorities define the intended order; insertion is deliberately reversed."

    else:
        raise ValueError(f"unknown scheduler id: {scheduler_id}")

    return ScenarioRun(
        scheduler_id, "S03", final_time, recorder.snapshot(), note
    )


def expected_same_time_ordering_trace() -> tuple[TraceRecord, ...]:
    recorder = TraceRecorder()
    for name in ("task-a", "task-b", "task-c"):
        recorder.record(0, "activation", name)
    return recorder.snapshot()
