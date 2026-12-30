"""Tests for append-only event/process history and stable timeline paging."""

import pytest

from social_dynamics_simulation.core.history.observations import (
    HistoryRecord,
    ObservationHistory,
)
from social_dynamics_simulation.ui.ui_observation_contracts import (
    EventObservation,
    ProcessObservation,
)


def event(event_id: str, tick: int, run_id: str = "run-history") -> EventObservation:
    return EventObservation(
        "sds-event-observation-v1",
        event_id,
        run_id,
        tick,
        "storm_changed",
        "Storm changed",
        "storm_model",
        "storm-v1",
        "{}",
    )


def process(tick: int, run_id: str = "run-history") -> ProcessObservation:
    return ProcessObservation(
        "sds-process-observation-v1",
        run_id,
        tick,
        "water-step",
        "Water step",
        "water-v1",
        "Water state updated",
        "{}",
    )


def test_append_is_immutable_and_keeps_event_and_process_categories_distinct():
    empty = ObservationHistory("run-history")
    after_event = empty.append("event-record", event("storm-1", 2))
    after_process = after_event.append("process-record", process(2))

    assert empty.records == ()
    assert [item.sequence for item in after_process.records] == [0, 1]
    assert [item.kind for item in after_process.records] == ["event", "process"]
    assert isinstance(after_process.records[0].observation, EventObservation)
    assert isinstance(after_process.records[1].observation, ProcessObservation)


def test_timeline_uses_tick_then_stable_append_order_for_same_tick():
    history = ObservationHistory("run-history")
    history = history.append("same-tick-event", event("e-2", 2))
    history = history.append("same-tick-process", process(2))
    history = history.append("middle-tick", process(3))
    history = history.append("later-tick", event("e-4", 4))

    assert [record.record_id for record in history.timeline()] == [
        "same-tick-event",
        "same-tick-process",
        "middle-tick",
        "later-tick",
    ]


def test_duplicate_ids_run_mismatch_and_backwards_ticks_are_rejected():
    history = ObservationHistory("run-history").append("record-1", event("e-1", 3))
    with pytest.raises(ValueError, match="unique"):
        history.append("record-1", process(3))
    with pytest.raises(ValueError, match="run_id"):
        history.append("record-2", event("e-2", 3, "another-run"))
    with pytest.raises(ValueError, match="backwards"):
        history.append("record-2", process(2))


def test_history_rejects_sequence_gaps_and_duplicate_record_ids():
    first = HistoryRecord(0, "first", "event", event("e-1", 1))
    with pytest.raises(ValueError, match="contiguous"):
        ObservationHistory(
            "run-history", (first, HistoryRecord(2, "third", "process", process(1)))
        )
    with pytest.raises(ValueError, match="unique"):
        ObservationHistory(
            "run-history", (first, HistoryRecord(1, "first", "process", process(1)))
        )


def test_pages_cover_timeline_once_and_cursor_boundary_is_stable():
    history = ObservationHistory("run-history")
    for index in range(5):
        history = history.append(f"record-{index}", event(f"event-{index}", index))
    first = history.page(limit=2)
    second = history.page(limit=2, cursor=first.next_cursor)
    third = history.page(limit=2, cursor=second.next_cursor)

    assert [r.record_id for r in first.records + second.records + third.records] == [
        f"record-{index}" for index in range(5)
    ]
    assert first.has_more and second.has_more
    assert not third.has_more
    assert third.next_cursor is None


def test_cursor_pins_original_snapshot_when_history_is_appended():
    original = ObservationHistory("run-history")
    for index in range(3):
        original = original.append(f"record-{index}", event(f"event-{index}", index))
    first = original.page(limit=1)
    extended = original.append("record-3", event("event-3", 3))
    second = extended.page(limit=5, cursor=first.next_cursor)

    assert [r.record_id for r in second.records] == ["record-1", "record-2"]
    assert second.snapshot_count == 3
    assert not second.has_more


def test_empty_history_and_exact_page_boundary():
    empty = ObservationHistory("run-history").page()
    assert empty.records == ()
    assert empty.next_cursor is None
    assert not empty.has_more

    history = ObservationHistory("run-history")
    history = history.append("one", event("e-1", 1))
    history = history.append("two", event("e-2", 2))
    page = history.page(limit=2)
    assert len(page.records) == 2
    assert page.next_cursor is None
    assert not page.has_more


@pytest.mark.parametrize("limit", [0, -1, 501, True, 1.5])
def test_invalid_page_limits_are_rejected(limit):
    with pytest.raises(ValueError, match="limit"):
        ObservationHistory("run-history").page(limit=limit)


@pytest.mark.parametrize(
    "cursor",
    [
        "",
        "wrong:1:0",
        "sds-history-v1:x:0",
        "sds-history-v1:-1:0",
        "sds-history-v1:0:-1",
    ],
)
def test_invalid_cursors_are_rejected(cursor):
    with pytest.raises(ValueError, match="cursor"):
        ObservationHistory("run-history").page(cursor=cursor)


def test_cursor_cannot_reference_future_or_out_of_bounds_snapshot():
    history = ObservationHistory("run-history")
    with pytest.raises(ValueError, match="newer"):
        history.page(cursor="sds-history-v1:1:0")
    with pytest.raises(ValueError, match="offset"):
        history.page(cursor="sds-history-v1:0:1")
