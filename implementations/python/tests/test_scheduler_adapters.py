"""Tests for executable cross-scheduler scenario adapters."""

import pytest

from social_dynamics_simulation.experiments.scheduling.contracts import (
    SCHEDULER_PROFILES,
    assert_trace_equal,
)
from social_dynamics_simulation.experiments.scheduling.scenarios import (
    expected_cancellation_rescheduling_trace,
    expected_equal_tie_breaking_trace,
    expected_irregular_event_timing_trace,
    expected_long_inactive_interval_trace,
    expected_mixed_regular_irregular_trace,
    expected_multi_rate_activity_trace,
    expected_positive_time_and_zero_time_trace,
    expected_process_suspension_trace,
    expected_regular_activity_trace,
    expected_same_time_ordering_trace,
    run_cancellation_rescheduling,
    run_equal_tie_breaking,
    run_irregular_event_timing,
    run_long_inactive_interval,
    run_mixed_regular_irregular,
    run_multi_rate_activity,
    run_positive_time_and_zero_time_events,
    run_process_suspension_and_event_waiting,
    run_regular_activity,
    run_same_time_ordering,
    run_split_horizon_continuity,
)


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
    assert result.final_time == 4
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
    assert result.final_time == 3
    assert result.mapping_note
    assert_trace_equal(expected_mixed_regular_irregular_trace(), result.trace)


def test_mixed_scenario_rejects_fixed_step_for_irregular_event_times():
    with pytest.raises(ValueError, match="does not support native mixed"):
        run_mixed_regular_irregular("fixed_step")


@pytest.mark.parametrize(
    "scheduler_id", ["mason_event", "mesa_hybrid", "engine_hybrid"]
)
def test_cancellation_and_rescheduling_scenario_matches_expected_trace(scheduler_id):
    result = run_cancellation_rescheduling(scheduler_id)
    assert result.scenario_id == "S05"
    assert result.final_time == 5
    assert_trace_equal(expected_cancellation_rescheduling_trace(), result.trace)


def test_cancellation_scenario_rejects_unsupported_schedulers():
    with pytest.raises(ValueError, match="does not support native cancellation"):
        run_cancellation_rescheduling("simpy_process")


@pytest.mark.parametrize(
    "scheduler_id",
    ["mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid"],
)
def test_long_inactive_interval_scenario_matches_expected_trace(scheduler_id):
    result = run_long_inactive_interval(scheduler_id)
    assert result.scenario_id == "S06"
    assert result.final_time == 1000
    assert_trace_equal(expected_long_inactive_interval_trace(), result.trace)


def test_sparse_interval_scenario_rejects_fixed_step():
    with pytest.raises(ValueError, match="does not support sparse"):
        run_long_inactive_interval("fixed_step")


@pytest.mark.parametrize(
    "scheduler_id",
    ["fixed_step", "mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid"],
)
def test_regular_activity_scenario_matches_expected_trace(scheduler_id):
    result = run_regular_activity(scheduler_id)
    assert result.scenario_id == "S01"
    assert_trace_equal(expected_regular_activity_trace(), result.trace)
    assert result.final_time == (3 if scheduler_id == "fixed_step" else 2)
    assert result.mapping_note


@pytest.mark.parametrize("scheduler_id", ["mason_event", "simpy_process"])
def test_multiple_activity_rates_scenario_matches_native_expected_trace(scheduler_id):
    result = run_multi_rate_activity(scheduler_id)
    assert result.scenario_id == "S07"
    assert_trace_equal(expected_multi_rate_activity_trace(scheduler_id), result.trace)
    assert result.final_time == 4
    assert result.mapping_note


@pytest.mark.parametrize("scheduler_id", ["fixed_step", "mesa_hybrid", "engine_hybrid"])
def test_multiple_activity_rates_rejects_unsupported_schedulers(scheduler_id):
    with pytest.raises(ValueError, match="multiple activity rates"):
        run_multi_rate_activity(scheduler_id)


def test_process_suspension_and_event_waiting_scenario_matches_expected_trace():
    result = run_process_suspension_and_event_waiting()
    assert result.scenario_id == "S08"
    assert result.final_time == 2
    assert_trace_equal(expected_process_suspension_trace(), result.trace)


@pytest.mark.parametrize(
    "scheduler_id", ["fixed_step", "mason_event", "mesa_hybrid", "engine_hybrid"]
)
def test_process_suspension_scenario_rejects_unsupported_schedulers(scheduler_id):
    from social_dynamics_simulation.experiments.scheduling.contracts import (
        SCENARIOS,
        SCHEDULER_PROFILES,
    )

    scenario = next(item for item in SCENARIOS if item.scenario_id == "S08")
    profile = next(
        item for item in SCHEDULER_PROFILES if item.scheduler_id == scheduler_id
    )
    assert not (scenario.required_capabilities <= profile.capabilities)


def test_positive_time_and_zero_time_event_scenario_matches_expected_trace():
    result = run_positive_time_and_zero_time_events()
    assert result.scenario_id == "S09"
    assert result.final_time == 3
    assert_trace_equal(expected_positive_time_and_zero_time_trace(), result.trace)


@pytest.mark.parametrize(
    "scheduler_id", ["fixed_step", "mason_event", "simpy_process", "mesa_hybrid"]
)
def test_positive_time_advancement_scenario_is_not_claimed_by_other_schedulers(
    scheduler_id,
):
    from social_dynamics_simulation.experiments.scheduling.contracts import (
        SCENARIOS,
        SCHEDULER_PROFILES,
    )

    scenario = next(item for item in SCENARIOS if item.scenario_id == "S09")
    profile = next(
        item for item in SCHEDULER_PROFILES if item.scheduler_id == scheduler_id
    )
    assert not (scenario.required_capabilities <= profile.capabilities)


@pytest.mark.parametrize(
    "scheduler_id",
    ["fixed_step", "mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid"],
)
def test_equal_priority_and_equal_stage_tie_breaking_exposes_native_order(
    scheduler_id,
):
    result = run_equal_tie_breaking(scheduler_id)
    assert result.scenario_id == "S10"
    assert result.mapping_note
    assert result.final_time == (1 if scheduler_id == "fixed_step" else 0)
    assert_trace_equal(expected_equal_tie_breaking_trace(), result.trace)

    repeated = run_equal_tie_breaking(scheduler_id)
    assert repeated.final_time == result.final_time
    assert_trace_equal(result.trace, repeated.trace)


@pytest.mark.parametrize(
    "scheduler_id",
    ["fixed_step", "mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid"],
)
def test_split_run_horizon_matches_uninterrupted_run(scheduler_id):
    segmented = run_split_horizon_continuity(scheduler_id, split=True)
    uninterrupted = run_split_horizon_continuity(scheduler_id, split=False)

    assert segmented.scenario_id == "S14"
    assert uninterrupted.scenario_id == "S14"
    assert segmented.final_time == uninterrupted.final_time == 5
    assert segmented.mapping_note
    assert uninterrupted.mapping_note
    assert_trace_equal(uninterrupted.trace, segmented.trace)
