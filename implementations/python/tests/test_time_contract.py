"""Conformance tests for the approved V3 integer-tick and exclusive-time contract."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.scheduling.engines.engine_hybrid import AdvanceContext, EngineHybrid
from social_dynamics_simulation.scheduling.adapters.engine_hybrid_scheduler_adapter import EngineHybridSchedulerBackend
from social_dynamics_simulation.scheduling.engines.event_scheduler import EventScheduler
from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import FixedStepSchedulerBackend
from social_dynamics_simulation.scheduling.engines.hybrid_abm import HybridABM, HybridContext
from social_dynamics_simulation.scheduling.adapters.mason_event_scheduler_adapter import MasonEventSchedulerBackend
from social_dynamics_simulation.scheduling.adapters.mesa_hybrid_scheduler_adapter import MesaHybridSchedulerBackend
from social_dynamics_simulation.core.time import validate_tick
from social_dynamics_simulation.scheduling.engines.process_des import Environment
from social_dynamics_simulation.scheduling.adapters.simpy_process_scheduler_adapter import SimPyProcessSchedulerBackend
from social_dynamics_simulation.core.time import (
    validate_tick as canonical_validate_tick,
)


@dataclass
class HybridRecorder:
    name: str
    stage: int
    calls: list[int]

    def step(self, context: HybridContext) -> None:
        self.calls.append(context.time)


@dataclass
class EngineRecorder:
    name: str
    intervals: list[tuple[int, int]]

    def advance(self, context: AdvanceContext) -> None:
        self.intervals.append((context.start_time, context.end_time))


def test_legacy_time_module_reexports_canonical_tick_validator():
    assert validate_tick is canonical_validate_tick


def test_public_tick_validation_rejects_bool_float_negative_and_string():
    for invalid in (True, 1.0, 1.5, -1, "2"):
        with pytest.raises(ValueError, match="non-negative integer tick"):
            validate_tick(invalid)


def test_event_scheduler_exclusive_horizon_leaves_boundary_event_pending():
    scheduler = EventScheduler()
    calls = []
    scheduler.schedule_at(2, lambda handle, tick: calls.append(tick))

    assert scheduler.run_before(2) == 0
    assert scheduler.now == 2
    assert calls == []
    assert scheduler.pending_count == 1

    assert scheduler.run_before(3) == 1
    assert calls == [2]


def test_hybrid_scheduler_exclusive_horizon_leaves_boundary_work_pending():
    scheduler = HybridABM()
    calls = []
    scheduler.register(HybridRecorder("process", 0, calls))
    scheduler.schedule_at(2, lambda handle, tick: calls.append(tick))

    scheduler.run_before(2)
    assert calls == [0, 1]
    assert scheduler.now == 2
    assert scheduler.pending_event_count == 1

    scheduler.run_before(3)
    assert calls == [0, 1, 2, 2]


def test_engine_scheduler_exclusive_horizon_advances_interval_but_not_boundary_event():
    engine = EngineHybrid()
    intervals = []
    events = []
    engine.register(EngineRecorder("continuous", intervals))
    engine.schedule_at(2, lambda handle, tick: events.append(tick))

    engine.run_before(2)
    assert intervals == [(0, 1), (1, 2)]
    assert events == []
    assert engine.now == 2
    assert engine.pending_event_count == 1

    engine.run_before(3)
    assert events == [2]
    assert intervals == [(0, 1), (1, 2), (2, 3)]


def test_process_environment_exclusive_horizon_does_not_resume_at_boundary():
    environment = Environment()
    calls = []

    def worker():
        calls.append(environment.now)
        yield environment.timeout(2)
        calls.append(environment.now)

    environment.process(worker())
    environment.run_before(2)
    assert calls == [0]
    assert environment.now == 2

    environment.run_before(3)
    assert calls == [0, 2]


def test_fixed_step_backend_executes_ticks_in_half_open_advance_interval():
    class Counter:
        name = "counter"
        stage = 0

        def __init__(self):
            self.ticks = []

        def step(self, context):
            self.ticks.append(context.tick)

    process = Counter()
    backend = FixedStepSchedulerBackend(lambda state: [process])
    backend.initialize(None)
    backend.advance_to(2)
    assert process.ticks == [0, 1]
    assert backend.current_time == 2
    backend.advance_to(3)
    assert process.ticks == [0, 1, 2]


@pytest.mark.parametrize("bad_tick", [True, 1.0, 1.5, -1])
def test_all_native_event_schedulers_reject_non_integer_public_time(bad_tick):
    for scheduler in (EventScheduler(), HybridABM(), EngineHybrid(), Environment()):
        with pytest.raises(ValueError, match="non-negative integer tick"):
            scheduler.schedule_at(bad_tick, lambda handle, tick: None) if hasattr(
                scheduler, "schedule_at"
            ) else scheduler.timeout(bad_tick)


def test_fixed_step_backend_rejects_non_integer_advance_target():
    backend = FixedStepSchedulerBackend(lambda state: [])
    backend.initialize(None)
    with pytest.raises(ValueError, match="non-negative integer tick"):
        backend.advance_to(1.5)


@pytest.mark.parametrize(
    "backend",
    [
        MasonEventSchedulerBackend(lambda state, scheduler: None),
        MesaHybridSchedulerBackend(lambda state, scheduler: None),
        EngineHybridSchedulerBackend(lambda state, engine: None),
        SimPyProcessSchedulerBackend(lambda state, environment: None),
    ],
)
def test_non_fixed_runtime_adapters_reject_fractional_horizons(backend):
    backend.initialize(None)
    with pytest.raises(ValueError, match="non-negative integer tick"):
        backend.advance_to(1.5)
