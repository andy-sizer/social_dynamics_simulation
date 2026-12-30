"""Tests for common scheduler scenario definitions and trace recording."""

# ruff: noqa: I001

import pytest

from social_dynamics_simulation.experiments.scheduling.contracts import (
    Capability,
    SCENARIOS,
    SCHEDULER_PROFILES,
    TraceRecorder,
    applicability_matrix,
    assert_trace_equal,
    scenario_applicability,
)


def test_profile_and_scenario_ids_are_unique():
    assert len({profile.scheduler_id for profile in SCHEDULER_PROFILES}) == 5
    assert len({scenario.scenario_id for scenario in SCENARIOS}) == len(SCENARIOS)


def test_applicability_matrix_is_complete_and_explicit():
    matrix = applicability_matrix()
    assert len(matrix) == len(SCENARIOS) * len(SCHEDULER_PROFILES)
    fixed_sparse = next(
        item
        for item in matrix
        if item.scheduler_id == "fixed_step" and item.scenario_id == "S06"
    )
    assert fixed_sparse.applicable is False
    assert Capability.SPARSE_TIME_ADVANCE in fixed_sparse.missing_capabilities


def test_cancellation_scenario_excludes_fixed_step_and_process_des():
    scenario = next(item for item in SCENARIOS if item.scenario_id == "S05")
    fixed = next(
        item for item in SCHEDULER_PROFILES if item.scheduler_id == "fixed_step"
    )
    process = next(
        item for item in SCHEDULER_PROFILES if item.scheduler_id == "simpy_process"
    )
    assert not scenario_applicability(fixed, scenario).applicable
    assert not scenario_applicability(process, scenario).applicable


def test_trace_recorder_assigns_stable_insertion_sequence_and_sorts_payload():
    recorder = TraceRecorder()
    first = recorder.record(1, "event", "alpha", z=3, a="x")
    second = recorder.record(1, "event", "beta")
    assert first.sequence == 0
    assert first.payload == (("a", "x"), ("z", 3))
    assert second.sequence == 1
    assert recorder.snapshot() == (first, second)


def test_trace_snapshot_is_immutable_and_does_not_expose_internal_list():
    recorder = TraceRecorder()
    recorder.record(0, "process", "start")
    snapshot = recorder.snapshot()
    recorder.record(1, "process", "end")
    assert len(snapshot) == 1
    assert len(recorder.snapshot()) == 2


@pytest.mark.parametrize("time", [True, float("inf"), float("nan"), "1"])
def test_invalid_trace_times_are_rejected(time):
    with pytest.raises(ValueError, match="non-negative integer tick"):
        TraceRecorder().record(time, "event", "x")


def test_invalid_trace_payload_is_rejected():
    with pytest.raises(ValueError, match="scalar"):
        TraceRecorder().record(0, "event", "x", data=[1, 2])


def test_assert_trace_equal_reports_first_difference():
    recorder = TraceRecorder()
    recorder.record(0, "event", "expected")
    expected = recorder.snapshot()
    other = TraceRecorder()
    other.record(0, "event", "actual")
    with pytest.raises(AssertionError, match="differs at index 0"):
        assert_trace_equal(expected, other.snapshot())


def test_assert_trace_equal_reports_length_difference():
    recorder = TraceRecorder()
    expected = recorder.snapshot()
    other = TraceRecorder()
    other.record(0, "event", "actual")
    with pytest.raises(AssertionError, match="lengths differ"):
        assert_trace_equal(expected, other.snapshot())


def test_irregular_event_scenario_excludes_fixed_step_without_time_quantisation():
    scenario = next(item for item in SCENARIOS if item.scenario_id == "S02")
    fixed = next(
        item for item in SCHEDULER_PROFILES if item.scheduler_id == "fixed_step"
    )
    assert not scenario_applicability(fixed, scenario).applicable


def test_all_scheduler_profiles_advertise_approved_v3_time_semantics():
    required = {
        Capability.INTEGER_MODEL_TIME,
        Capability.EXCLUSIVE_HORIZON,
        Capability.HALF_OPEN_INTERVALS,
    }
    assert all(required <= profile.capabilities for profile in SCHEDULER_PROFILES)
