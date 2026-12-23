"""Tests for executable cross-scheduler scenario adapters."""

import pytest

from scheduler_adapters import (
    expected_irregular_event_timing_trace,
    expected_mixed_regular_irregular_trace,
    expected_same_time_ordering_trace,
    run_irregular_event_timing,
    run_mixed_regular_irregular,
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


@pytest.mark.parametrize(
    "scheduler_id",
    ["mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid"],
)
def test_irregular_event_timing_scenario_produces_common_expected_trace(scheduler_id):
    result = run_irregular_event_timing(scheduler_id)
    assert result.scenario_id == "S02"
    assert result.final_time == 2.0
    assert result.mapping_note
    assert_trace_equal(expected_irregular_event_timing_trace(), result.trace)


def test_irregular_event_scenario_rejects_fixed_step_without_quantisation():
    with pytest.raises(ValueError, match="does not support native irregular"):
        run_irregular_event_timing("fixed_step")


@pytest.mark.parametrize(
    "scheduler_id",
    ["mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid"],
)
def test_mixed_regular_irregular_scenario_produces_common_trace(scheduler_id):
    result = run_mixed_regular_irregular(scheduler_id)
    assert result.scenario_id == "S04"
    assert result.final_time == 1.5
    assert result.mapping_note
    assert_trace_equal(expected_mixed_regular_irregular_trace(), result.trace)


def test_mixed_scenario_rejects_fixed_step_for_irregular_event_times():
    with pytest.raises(ValueError, match="does not support native mixed"):
        run_mixed_regular_irregular("fixed_step")
