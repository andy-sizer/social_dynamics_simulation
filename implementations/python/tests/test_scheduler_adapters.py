"""Tests for executable cross-scheduler scenario adapters."""

import pytest

from scheduler_adapters import (
    expected_same_time_ordering_trace,
    run_same_time_ordering,
)
from scheduler_experiment import SCHEDULER_PROFILES, assert_trace_equal


@pytest.mark.parametrize(
    "scheduler_id",
    [profile.scheduler_id for profile in SCHEDULER_PROFILES],
)
def test_same_time_ordering_scenario_produces_common_expected_trace(scheduler_id):
    result = run_same_time_ordering(scheduler_id)
    assert result.scenario_id == "S03"
    assert result.final_time == (1 if scheduler_id == "fixed_step" else 0)
    assert result.mapping_note
    assert_trace_equal(expected_same_time_ordering_trace(), result.trace)


def test_unknown_scheduler_is_rejected():
    with pytest.raises(ValueError, match="unknown scheduler"):
        run_same_time_ordering("unknown")
