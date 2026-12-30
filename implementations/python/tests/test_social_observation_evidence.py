"""API and scientific-guardrail tests for observation measurement evidence."""

from dataclasses import FrozenInstanceError

import pytest

from social_dynamics_simulation.core.history.records import (
    RunHistory,
    RunHistoryRecorder,
)
from social_dynamics_simulation.social.evidence.observation import (
    ObservationEvidenceLedger,
)


def add(ledger, observer, status, **kwargs):
    return ledger.record(
        "b",
        "a",
        "cooperation",
        status,
        observer,
        "scan",
        "protocol-1",
        10,
        20,
        f"source-{observer}",
        **kwargs,
    )


def test_empty_and_immutable_report_snapshot():
    ledger = ObservationEvidenceLedger()
    assert ledger.reports == ()
    report = add(ledger, "observer-a", "present")
    assert report.pair == ("a", "b")
    assert ledger.reports == (report,)
    with pytest.raises(FrozenInstanceError):
        report.status = "absent"


@pytest.mark.parametrize(
    "field,value",
    [
        ("first_id", ""),
        ("second_id", " "),
        ("construct", ""),
        ("observer_id", ""),
        ("method", ""),
        ("protocol_id", ""),
        ("evidence_ref", ""),
    ],
)
def test_rejects_blank_required_text(field, value):
    ledger = ObservationEvidenceLedger()
    args = dict(
        first_id="a",
        second_id="b",
        construct="care",
        status="present",
        observer_id="obs",
        method="scan",
        protocol_id="p",
        sample_start_tick=0,
        sample_end_tick=1,
        evidence_ref="ref",
    )
    args[field] = value
    with pytest.raises(ValueError):
        ledger.record(**args)
    assert ledger.reports == ()


def test_rejects_self_pair_and_unknown_status():
    ledger = ObservationEvidenceLedger()
    with pytest.raises(ValueError, match="distinct"):
        ledger.record("a", "a", "care", "present", "o", "m", "p", 0, 1, "r")
    with pytest.raises(ValueError, match="status"):
        ledger.record("a", "b", "care", "maybe", "o", "m", "p", 0, 1, "r")


@pytest.mark.parametrize(
    "start,end", [(-1, 1), (True, 2), (0, False), (0, 1.2), (2, 2), (3, 2)]
)
def test_rejects_invalid_sample_interval(start, end):
    ledger = ObservationEvidenceLedger()
    with pytest.raises(ValueError):
        ledger.record("a", "b", "care", "present", "o", "m", "p", start, end, "r")


@pytest.mark.parametrize(
    "earliest,latest", [(1, None), (None, 1), (-1, 0), (4, 3), (0, 1), (4, 4)]
)
def test_rejects_invalid_event_uncertainty(earliest, latest):
    ledger = ObservationEvidenceLedger()
    with pytest.raises(ValueError):
        ledger.record(
            "a",
            "b",
            "care",
            "present",
            "o",
            "m",
            "p",
            1,
            4,
            "r",
            event_earliest_tick=earliest,
            event_latest_tick=latest,
        )


def test_accepts_exact_and_uncertain_event_time_with_half_open_bound():
    ledger = ObservationEvidenceLedger()
    exact = ledger.record(
        "a",
        "b",
        "care",
        "present",
        "o1",
        "m",
        "p",
        1,
        4,
        "r1",
        event_earliest_tick=2,
        event_latest_tick=2,
    )
    uncertain = ledger.record(
        "a",
        "b",
        "care",
        "present",
        "o2",
        "m",
        "p",
        1,
        4,
        "r2",
        event_earliest_tick=1,
        event_latest_tick=3,
    )
    assert (exact.event_earliest_tick, exact.event_latest_tick) == (2, 2)
    assert (uncertain.event_earliest_tick, uncertain.event_latest_tick) == (1, 3)


def test_effort_value_and_unit_must_be_supplied_together():
    ledger = ObservationEvidenceLedger()
    with pytest.raises(ValueError, match="requires"):
        add(ledger, "o1", "present", effort_unit="minutes")
    with pytest.raises(ValueError, match="effort_unit"):
        add(ledger, "o1", "present", effort=2)
    with pytest.raises(ValueError, match="effort"):
        add(ledger, "o1", "present", effort=True, effort_unit="minutes")
    with pytest.raises(ValueError, match="effort"):
        add(ledger, "o1", "present", effort=float("nan"), effort_unit="minutes")
    with pytest.raises(ValueError, match="effort"):
        add(ledger, "o1", "present", effort=0, effort_unit="minutes")
    with pytest.raises(ValueError, match="effort_unit"):
        add(ledger, "o1", "present", effort=2, effort_unit="")
    report = add(ledger, "o1", "present", effort=2, effort_unit="minutes")
    assert (report.effort, report.effort_unit) == (2.0, "minutes")


def test_duplicate_same_observer_window_rejected_but_other_observers_allowed():
    ledger = ObservationEvidenceLedger()
    add(ledger, "o1", "present")
    add(ledger, "o2", "present")
    with pytest.raises(ValueError, match="duplicate"):
        add(ledger, "o1", "absent")
    assert len(ledger.reports) == 2


def test_conflict_report_preserves_both_sides_and_excludes_unknown():
    ledger = ObservationEvidenceLedger()
    add(ledger, "o1", "present")
    add(ledger, "o2", "absent")
    add(ledger, "o3", "unknown")
    (conflict,) = ledger.conflicts()
    assert conflict.present_observers == ("o1",)
    assert conflict.absent_observers == ("o2",)
    assert ledger.conflicts() == (conflict,)


def test_no_conflict_for_single_status_or_different_protocol_method_or_window():
    ledger = ObservationEvidenceLedger()
    add(ledger, "o1", "present")
    ledger.record(
        "a", "b", "cooperation", "absent", "o2", "interview", "protocol-1", 10, 20, "r2"
    )
    ledger.record(
        "a", "b", "cooperation", "absent", "o3", "scan", "protocol-2", 10, 20, "r3"
    )
    ledger.record(
        "a", "b", "cooperation", "absent", "o4", "scan", "protocol-1", 11, 20, "r4"
    )
    assert ledger.conflicts() == ()


def test_replicate_summary_counts_only_independent_observer_pairs():
    ledger = ObservationEvidenceLedger()
    add(ledger, "o1", "present")
    add(ledger, "o2", "present")
    add(ledger, "o3", "absent")
    add(ledger, "o4", "unknown")
    (summary,) = ledger.replicate_summaries()
    assert summary.report_count == 4
    assert summary.observer_count == 3
    assert summary.comparable_pair_count == 3
    assert summary.agreeing_pair_count == 1
    assert summary.disagreeing_pair_count == 2
    assert summary.unknown_report_count == 1


def test_repeated_codes_by_one_observer_are_not_independent_comparisons():
    ledger = ObservationEvidenceLedger()
    add(ledger, "o1", "present")
    add(ledger, "o2", "unknown")
    (summary,) = ledger.replicate_summaries()
    assert summary.observer_count == 1
    assert summary.comparable_pair_count == 0
    assert summary.agreeing_pair_count == 0
    assert summary.disagreeing_pair_count == 0


def test_multiple_comparison_groups_have_deterministic_order():
    ledger = ObservationEvidenceLedger()
    ledger.record("z", "a", "care", "present", "o1", "scan", "p", 0, 2, "r1")
    ledger.record("a", "b", "care", "absent", "o2", "scan", "p", 0, 2, "r2")
    summaries = ledger.replicate_summaries()
    assert tuple(item.pair for item in summaries) == (("a", "b"), ("a", "z"))
    assert ledger.conflicts() == ()


def test_unknown_only_report_does_not_create_conflict_or_comparison():
    ledger = ObservationEvidenceLedger()
    add(ledger, "o1", "unknown")
    assert ledger.conflicts() == ()
    (summary,) = ledger.replicate_summaries()
    assert summary.observer_count == 0
    assert summary.comparable_pair_count == 0
    assert summary.unknown_report_count == 1


def test_non_string_required_identifier_is_rejected():
    ledger = ObservationEvidenceLedger()
    with pytest.raises(ValueError, match="first_id"):
        ledger.record(3, "b", "care", "present", "o", "m", "p", 0, 1, "r")


def test_non_numeric_effort_is_rejected():
    ledger = ObservationEvidenceLedger()
    with pytest.raises(ValueError, match="effort"):
        add(ledger, "o", "present", effort="many", effort_unit="minutes")


def test_observation_evidence_records_report_in_run_history():
    history = RunHistory("observation-history")
    history.start_segment("fixed_step", 0)
    ledger = ObservationEvidenceLedger(RunHistoryRecorder(history))
    report = add(ledger, "observer-a", "present", effort=2.5, effort_unit="hours")

    observations = [item for item in history.records if item.kind == "observation"]
    assert len(observations) == 1
    assert observations[0].tick == 20
    assert observations[0].payload["observation_type"] == "dyadic_observation_report"
    assert observations[0].payload["data"]["report_id"] == report.report_id
    assert observations[0].payload["data"]["effort"] == 2.5


def test_history_recorder_binding_validation_and_detach():
    with pytest.raises(TypeError, match="history_recorder"):
        ObservationEvidenceLedger(object())

    ledger = ObservationEvidenceLedger()
    with pytest.raises(TypeError, match="recorder"):
        ledger.bind_history_recorder(object())

    history = RunHistory("observation-recorder-binding")
    history.start_segment("fixed_step", 0)
    ledger.bind_history_recorder(RunHistoryRecorder(history))
    add(ledger, "observer-a", "present")
    ledger.bind_history_recorder(None)
    add(ledger, "observer-b", "absent")

    observations = [item for item in history.records if item.kind == "observation"]
    assert len(observations) == 1
    assert len(ledger.reports) == 2
