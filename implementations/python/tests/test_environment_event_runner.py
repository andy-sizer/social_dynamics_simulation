"""Contract tests for generic environmental-event orchestration."""

from types import SimpleNamespace

import pytest

from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
    EnvironmentalEventPlan,
    EnvironmentalEventRunner,
)


class RecordingBackend:
    def __init__(self):
        self.events = []
        self.actions = []
        self.tick = 0

    def schedule(self, event):
        self.events.append(event)

    def start(self):
        self.actions.append(("start", self.tick))

    def advance_to(self, exclusive_tick):
        assert exclusive_tick >= self.tick
        self.tick = exclusive_tick
        self.actions.append(("advance", exclusive_tick))
        return exclusive_tick

    def observe(self):
        return {
            "tick": self.tick,
            "event_ids": tuple(
                item.event_id for item in self.events if item.tick < self.tick
            ),
        }


def event(event_id, kind, tick, payload=None):
    return EnvironmentalEvent.create(event_id, kind, tick, payload)


def test_event_payload_is_canonical_json_and_read_only():
    item = event("rain-1", "rainfall", 2, {"amount_mm": 4.5})
    assert item.payload["amount_mm"] == 4.5
    with pytest.raises(TypeError):
        item.payload["amount_mm"] = 9


@pytest.mark.parametrize(
    "kwargs",
    [
        {"event_id": "", "event_type": "storm", "tick": 0},
        {"event_id": "x", "event_type": "", "tick": 0},
        {"event_id": "x", "event_type": "storm", "tick": True},
        {"event_id": "x", "event_type": "storm", "tick": -1},
    ],
)
def test_event_rejects_invalid_identity_or_time(kwargs):
    with pytest.raises(ValueError):
        EnvironmentalEvent.create(**kwargs)


def test_event_rejects_non_portable_payload():
    with pytest.raises(ValueError, match="portable JSON"):
        event("bad", "storm", 0, {"bad": object()})


def test_plan_rejects_duplicate_ids_and_events_at_or_after_horizon():
    with pytest.raises(ValueError, match="unique"):
        EnvironmentalEventPlan(
            (event("same", "storm", 0), event("same", "flood", 1)),
            3,
            "sequential",
        )
    with pytest.raises(ValueError, match="before the exclusive horizon"):
        EnvironmentalEventPlan((event("late", "storm", 3),), 3, "single")


def test_plan_modes_distinguish_single_concurrent_and_sequential_events():
    single = EnvironmentalEventPlan((event("one", "storm", 0),), 2, "single")
    concurrent = EnvironmentalEventPlan(
        (event("storm", "storm", 1), event("waves", "wave", 1)),
        4,
        "concurrent",
    )
    sequential = EnvironmentalEventPlan(
        (event("storm", "storm", 0), event("flood", "flood", 2)),
        4,
        "sequential",
    )
    assert single.boundaries == (1,)
    assert concurrent.boundaries == (2,)
    assert sequential.boundaries == (1, 3)


def test_runner_schedules_all_events_before_start_and_captures_boundaries():
    backend = RecordingBackend()
    plan = EnvironmentalEventPlan(
        (
            event("flood", "flood", 3),
            event("storm", "storm", 0),
            event("waves", "wave", 0),
        ),
        6,
        "concurrent",
    )

    result = EnvironmentalEventRunner().run(plan, backend)

    assert [item.event_id for item in backend.events] == ["storm", "waves", "flood"]
    assert backend.actions[0] == ("start", 0)
    assert [frame.tick for frame in result.frames] == [1, 4]
    assert backend.tick == 6
    assert result.final_observation == {
        "tick": 6,
        "event_ids": ("storm", "waves", "flood"),
    }


def test_runner_rejects_backend_without_required_runtime_contract():
    plan = EnvironmentalEventPlan((event("one", "storm", 0),), 2, "single")
    with pytest.raises(TypeError, match="backend must implement"):
        EnvironmentalEventRunner().run(plan, object())


def test_single_mode_allows_multiple_occurrences_of_one_handler_type():
    plan = EnvironmentalEventPlan(
        (
            event("storm-start", "storm_lifecycle", 0, {"action": "start"}),
            event(
                "storm-end",
                "storm_lifecycle",
                5,
                {"action": "end"},
            ),
        ),
        7,
        "single",
    )
    assert plan.boundaries == (1, 6)


def test_concurrent_mode_requires_distinct_handler_types_at_same_tick():
    with pytest.raises(ValueError, match="different event types"):
        EnvironmentalEventPlan(
            (
                event("storm-a", "storm_lifecycle", 0),
                event("storm-b", "storm_lifecycle", 0),
            ),
            2,
            "concurrent",
        )


def test_runner_rejects_truncated_backend_history():
    class TruncatedBackend(RecordingBackend):
        def observe(self):
            return SimpleNamespace(
                run=SimpleNamespace(tick=self.tick),
                history=SimpleNamespace(has_more=True, next_cursor="cursor"),
            )

    plan = EnvironmentalEventPlan((event("one", "storm", 0),), 2, "single")
    with pytest.raises(ValueError, match="truncated event/process history"):
        EnvironmentalEventRunner().run(plan, TruncatedBackend())


def test_runner_rejects_final_observation_at_wrong_tick():
    class WrongTickBackend(RecordingBackend):
        def __init__(self):
            super().__init__()
            self.observation_count = 0

        def observe(self):
            self.observation_count += 1
            observed_tick = self.tick if self.observation_count == 1 else self.tick - 1
            return SimpleNamespace(
                run=SimpleNamespace(tick=observed_tick),
                history=None,
            )

    plan = EnvironmentalEventPlan((event("one", "storm", 0),), 2, "single")
    with pytest.raises(ValueError, match="exclusive horizon"):
        EnvironmentalEventRunner().run(plan, WrongTickBackend())


def test_runner_rejects_observation_at_wrong_event_boundary():
    class WrongBoundaryBackend(RecordingBackend):
        def observe(self):
            return SimpleNamespace(run=SimpleNamespace(tick=self.tick + 1))

    plan = EnvironmentalEventPlan((event("one", "storm", 0),), 2, "single")
    with pytest.raises(ValueError, match="event boundary observation"):
        EnvironmentalEventRunner().run(plan, WrongBoundaryBackend())


def test_event_plan_fingerprint_is_stable_and_sensitive_to_plan_content():
    first = EnvironmentalEventPlan(
        (event("storm-start", "storm_lifecycle", 0, {"action": "start"}),),
        3,
        "single",
    )
    equivalent = EnvironmentalEventPlan(
        (event("storm-start", "storm_lifecycle", 0, {"action": "start"}),),
        3,
        "single",
    )
    changed = EnvironmentalEventPlan(
        (event("storm-start", "storm_lifecycle", 1, {"action": "start"}),),
        3,
        "single",
    )

    assert first.fingerprint == equivalent.fingerprint
    assert first.fingerprint != changed.fingerprint
    assert len(first.fingerprint) == 64
