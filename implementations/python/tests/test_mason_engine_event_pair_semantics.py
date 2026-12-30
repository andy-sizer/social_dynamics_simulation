"""Restricted one-off event transfer tests for MASON and EngineHybrid."""

from __future__ import annotations

import pytest

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.contracts import PortableEventRef
from social_dynamics_simulation.scheduling.engines.portable_engine_hybrid import (
    PortableEngineHybrid,
)
from social_dynamics_simulation.scheduling.engines.portable_mason_scheduler import (
    PortableMasonEventScheduler,
)
from social_dynamics_simulation.scheduling.translators import (
    SchedulerPairTranslationError,
    engine_hybrid_event_only_to_mason,
    mason_event_to_engine_hybrid_event_only,
)

RUN_ID = "engine-mason-event-pair-test"


def make_registry(trace):
    registry = CallbackRegistry()

    def record_factory(payload):
        def record(event_ref, event_time):
            assert isinstance(event_ref, PortableEventRef)
            trace.append(
                (event_time, event_ref.run_id, event_ref.event_id, payload["label"])
            )

        return record

    registry.register("record", "record-event-v1", record_factory)
    return registry


def make_mason(trace):
    scheduler = PortableMasonEventScheduler(make_registry(trace))
    scheduler.bind_run_identity(RUN_ID)
    return scheduler


def make_engine(trace):
    scheduler = PortableEngineHybrid(
        integration_step=1, callback_registry=make_registry(trace)
    )
    scheduler.bind_run_identity(RUN_ID)
    return scheduler


def schedule_fixture(scheduler):
    first = scheduler.schedule_portable_at(
        2, "record", {"label": "later-priority"}, priority=1
    )
    scheduler.schedule_portable_at(
        2, "record", {"label": "earlier-priority"}, priority=0
    )
    moved = scheduler.schedule_portable_at(
        7, "record", {"label": "rescheduled"}, priority=3
    )
    scheduler.schedule_portable_at(5, "record", {"label": "ordinary"}, priority=0)
    scheduler.cancel_portable(first)
    scheduler.reschedule_portable(moved, 4, priority=-1)


@pytest.mark.parametrize("source_kind", ["mason", "engine"])
def test_mason_engine_event_only_switch_matches_uninterrupted_trace(source_kind):
    reference_trace = []
    source_trace = []
    target_trace = []

    reference = (
        make_mason(reference_trace)
        if source_kind == "mason"
        else make_engine(reference_trace)
    )
    source = (
        make_mason(source_trace)
        if source_kind == "mason"
        else make_engine(source_trace)
    )
    schedule_fixture(reference)
    schedule_fixture(source)
    reference.run_before(3)
    source.run_before(3)

    if source_kind == "mason":
        target = make_engine(target_trace)
        target.import_state(
            mason_event_to_engine_hybrid_event_only(source.export_state())
        )
    else:
        target = make_mason(target_trace)
        target_state = engine_hybrid_event_only_to_mason(source.export_state())
        restored = PortableMasonEventScheduler.from_state(
            target_state, target._callback_registry, run_id=RUN_ID
        )
        restored.bind_run_identity(RUN_ID)
        target = restored

    reference.run_before(9)
    target.run_before(9)
    assert source_trace + target_trace == reference_trace


def test_mason_to_engine_rejects_recurring_events():
    source = make_mason([])
    source.schedule_portable_every(3, "record", {"label": "recurring"}, start_time=2)
    with pytest.raises(SchedulerPairTranslationError, match="recurring"):
        mason_event_to_engine_hybrid_event_only(source.export_state())


def test_engine_to_mason_rejects_time_advance_processes():
    class Process:
        name = "continuous"
        state_schema_version = "continuous-state-v1"

        def advance(self, context):
            pass

        def export_state(self):
            return {}

        def import_state(self, state):
            pass

    source = make_engine([])
    source.register(Process())
    source.run_before(2)
    with pytest.raises(SchedulerPairTranslationError, match="processes"):
        engine_hybrid_event_only_to_mason(source.export_state())


def test_engine_to_mason_rejects_nonportable_callback_records():
    source = make_engine([])
    source.schedule_registered_at(2, "record", {"label": "registered"})
    source.run_before(0)
    state = source.export_state()
    state["events"][0]["event_ref_protocol_version"] = None
    with pytest.raises(SchedulerPairTranslationError, match="portable event"):
        engine_hybrid_event_only_to_mason(state)


def test_mason_to_engine_preserves_event_identity_and_queue_counters():
    source = make_mason([])
    source.schedule_portable_at(8, "record", {"label": "pending"}, priority=4)
    state = source.export_state()
    translated = mason_event_to_engine_hybrid_event_only(state)
    assert translated["now"] == state["now"]
    assert translated["next_event_id"] == state["next_event_id"]
    assert translated["next_sequence"] == state["next_sequence"]
    assert translated["events"][0]["event_id"] == state["events"][0]["event_id"]
    assert translated["events"][0]["sequence"] == state["events"][0]["sequence"]
