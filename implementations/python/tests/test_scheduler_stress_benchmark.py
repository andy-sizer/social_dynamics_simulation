# fmt: off
"""Fast contract checks for the trace-light scheduler stress runner."""
# ruff: noqa: I001
from __future__ import annotations

import sys
from pathlib import Path

# fmt: off

BENCHMARKS = Path(__file__).resolve().parents[1] / "benchmarks"
sys.path.insert(0, str(BENCHMARKS))
import run_scheduler_stress as stress  # noqa: E402


def test_small_case_counts_match_for_all_scheduler_adapters():
    case = stress.StressCase("TEST", population=3, horizon=10, event_count=7,
                             interaction_fanout=2, churn_period=3, compound=True)
    for scheduler_id in stress.SCHEDULERS:
        result = stress.run_case(scheduler_id, case)
        assert result["regular_callbacks"] == 30
        assert result["event_callbacks"] == 7
        assert result["rolling_checksum"] >= 0


def test_large_case_definitions_are_bounded_and_cover_dimensions():
    assert any(case.population >= 1_000 for case in stress.CASES)
    assert any(case.horizon >= 10_000 for case in stress.CASES)
    assert any(case.event_count for case in stress.CASES)
    assert any(case.interaction_fanout for case in stress.CASES)
    assert any(case.churn_period for case in stress.CASES)
    assert {case.active_ticks for case in stress.CASES if case.activity_period} >= {1, 5}
    assert any(case.event_burst_width for case in stress.CASES)


def test_independent_scheduler_instances_do_not_share_state():
    result = stress.run_isolation_check()
    assert result["passed"]
    assert set(result["adapters"]) == set(stress.SCHEDULERS)
    assert all(result["adapters"].values())


def test_lifecycle_capability_boundaries_are_explicit():
    from social_dynamics_simulation.scheduling.engines.event_scheduler import EventScheduler
    from social_dynamics_simulation.scheduling.engines.process_des import Environment
    from social_dynamics_simulation.scheduling.engines.hybrid_abm import HybridABM
    from social_dynamics_simulation.scheduling.engines.engine_hybrid import EngineHybrid

    event_scheduler = EventScheduler()
    recurring_count = {"value": 0}
    def cancel_recurring(handle, _time):
        recurring_count["value"] += 1
        event_scheduler.cancel(handle)
    event_scheduler.schedule_every(1, cancel_recurring, start_time=1)
    event_scheduler.run_until(4)
    assert recurring_count["value"] == 1

    for scheduler_type in (HybridABM, EngineHybrid):
        scheduler = scheduler_type()
        cancelled = {"value": 0}
        later = scheduler.schedule_at(
            2, lambda *_: cancelled.__setitem__("value", cancelled["value"] + 1)
        )
        scheduler.schedule_at(1, lambda *_: scheduler.cancel(later))
        scheduler.run_until(3)
        assert cancelled["value"] == 0

    environment = Environment()
    def finite_process():
        yield environment.timeout(1)
    process = environment.process(finite_process())
    environment.run(until=2)
    assert not process.alive

    class Process:
        stage = 0
        name = "fixed"
        def step(self, _context):
            pass
    fixed = stress._load("fixed_step")()
    fixed.register(Process())
    fixed.run(1)
    try:
        fixed.register(Process())
    except RuntimeError:
        pass
    else:
        raise AssertionError("fixed-step adapter unexpectedly accepted late registration")

    class MesaProcess:
        stage = 0
        name = "mesa"
        def step(self, _context):
            pass
    mesa = stress._load("mesa_hybrid")()
    mesa.register(MesaProcess())
    mesa.run_until(1)
    try:
        mesa.register(MesaProcess())
    except RuntimeError:
        pass
    else:
        raise AssertionError("Mesa adapter unexpectedly accepted late registration")
# fmt: on
