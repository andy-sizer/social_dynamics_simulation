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
# fmt: on
