"""Semantic tests for the restricted SW-D15 MASON/fixed-step event-pump pair."""

from copy import deepcopy

import pytest

from social_dynamics_simulation.scheduling.engines.event_scheduler import EventScheduler
from social_dynamics_simulation.scheduling.translators import (
    SchedulerPairTranslationError,
    fixed_step_event_pump_to_mason,
    mason_event_to_fixed_step_event_pump,
)


def portable_queue():
    return {
        "schema_version": "mason-event-queue-v2",
        "now": 4,
        "next_event_id": 5,
        "next_sequence": 6,
        "events": [
            {
                "event_id": 2,
                "time": 4,
                "priority": -1,
                "sequence": 3,
                "generation": 1,
                "interval": 2,
                "callback": {
                    "callback_id": "record",
                    "schema_version": "record-v1",
                    "payload": {"amount": 2},
                },
                "event_ref_protocol_version": "sds-portable-event-ref-v1",
            },
            {
                "event_id": 4,
                "time": 7,
                "priority": 3,
                "sequence": 5,
                "generation": 0,
                "interval": None,
                "callback": {
                    "callback_id": "record",
                    "schema_version": "record-v1",
                    "payload": {"amount": 4},
                },
                "event_ref_protocol_version": "sds-portable-event-ref-v1",
            },
        ],
    }


def test_bidirectional_translation_preserves_complete_portable_queue():
    queue = portable_queue()
    fixed = mason_event_to_fixed_step_event_pump(queue)

    assert fixed["tick"] == 4
    assert len(fixed["processes"]) == 1
    process = fixed["processes"][0]
    assert process["name"] == "mason_event_pump"
    assert process["stage"] == 0
    assert process["registration_order"] == 0
    assert process["process_protocol_version"] == "sds-recurring-process-v1"
    assert process["state"]["event_queue"] == queue

    restored = fixed_step_event_pump_to_mason(fixed)
    assert restored == queue


def test_fixed_step_translation_rejects_any_additional_process():
    fixed = mason_event_to_fixed_step_event_pump(portable_queue())
    fixed["processes"].append(
        {
            "name": "unrelated",
            "stage": 1,
            "registration_order": 1,
            "state_schema_version": "unrelated-v1",
            "process_protocol_version": "sds-recurring-process-v1",
            "state": {},
        }
    )

    with pytest.raises(
        SchedulerPairTranslationError, match="exactly one fixed-step event-pump"
    ):
        fixed_step_event_pump_to_mason(fixed)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        (lambda state: state.update(tick=5), "queue clock"),
        (
            lambda state: state["processes"][0].update(name="not_the_event_pump"),
            "approved MASON event-pump",
        ),
        (
            lambda state: state["processes"][0].update(stage=False),
            "approved MASON event-pump",
        ),
        (
            lambda state: state["processes"][0].update(registration_order=False),
            "approved MASON event-pump",
        ),
        (
            lambda state: state["processes"][0]["state"]["event_queue"]["events"][
                0
            ].update(event_ref_protocol_version=None),
            "portable event references",
        ),
        (
            lambda state: state["processes"][0]["state"]["event_queue"]["events"][
                0
            ].update(interval=0),
            "recurrence interval",
        ),
    ],
)
def test_fixed_step_translator_rejects_state_outside_contract(mutation, message):
    fixed = mason_event_to_fixed_step_event_pump(portable_queue())
    mutation(fixed)
    with pytest.raises(SchedulerPairTranslationError, match=message):
        fixed_step_event_pump_to_mason(fixed)


def test_mason_translator_rejects_nonportable_or_fractional_event_state():
    state = portable_queue()
    state["events"][0]["event_ref_protocol_version"] = None
    with pytest.raises(
        SchedulerPairTranslationError, match="portable event references"
    ):
        mason_event_to_fixed_step_event_pump(state)

    state = portable_queue()
    state["events"][0]["time"] = 4.5
    with pytest.raises(SchedulerPairTranslationError, match="event time"):
        mason_event_to_fixed_step_event_pump(state)


def test_event_scheduler_dispatch_guard_fails_without_silently_dropping_work():
    scheduler = EventScheduler()
    observed = []
    scheduler.schedule_at(2, lambda _handle, tick: observed.append(tick))
    scheduler.schedule_at(2, lambda _handle, tick: observed.append(tick))

    with pytest.raises(RuntimeError, match="dispatch limit exceeded"):
        scheduler.run_before(3, max_events=1)

    assert observed == [2]
    assert scheduler.failed is True
    assert scheduler.pending_count == 1
    with pytest.raises(RuntimeError, match="cannot continue"):
        scheduler.run_before(3)


def test_translator_does_not_mutate_source_queue():
    source = portable_queue()
    before = deepcopy(source)
    mason_event_to_fixed_step_event_pump(source)
    assert source == before
