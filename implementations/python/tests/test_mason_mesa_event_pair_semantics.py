"""Restricted event-only semantic probes for MASON and Mesa hybrid schedulers."""

import pytest
from hypothesis import assume, given, settings
from hypothesis import strategies as st

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.contracts import PortableEventRef
from social_dynamics_simulation.scheduling.engines.portable_hybrid_abm import (
    PortableHybridABM,
)
from social_dynamics_simulation.scheduling.engines.portable_mason_scheduler import (
    PortableMasonEventScheduler,
)
from social_dynamics_simulation.scheduling.translators import (
    mason_event_to_mesa_event_only,
    mesa_event_only_to_mason,
)


def make_registry(trace):
    registry = CallbackRegistry()

    def record_factory(payload):
        label = payload["label"]

        def record(event_ref, time):
            assert isinstance(event_ref, PortableEventRef)
            trace.append((time, label))

        return record

    registry.register("record", "record-event-v1", record_factory)
    return registry


def schedule_events(scheduler, events):
    scheduler.bind_run_identity("pair-run")
    for time, priority, label in events:
        scheduler.schedule_portable_at(
            time, "record", {"label": label}, priority=priority
        )


def test_mason_to_mesa_event_only_uninterrupted_and_switched_traces_match():
    events = [(2, 1, "late-priority"), (2, 0, "early-priority"), (5, 0, "later")]
    reference_trace = []
    reference = PortableMasonEventScheduler(make_registry(reference_trace))
    schedule_events(reference, events)
    reference.run_before(3)
    reference.run_before(6)

    source_trace = []
    source = PortableMasonEventScheduler(make_registry(source_trace))
    schedule_events(source, events)
    source.run_before(3)

    target_trace = []
    target = PortableHybridABM(
        step_size=1, callback_registry=make_registry(target_trace)
    )
    target.bind_run_identity("pair-run")
    target.import_state(mason_event_to_mesa_event_only(source.export_state()))
    target.run_before(6)

    assert source_trace + target_trace == reference_trace


def test_mesa_to_mason_event_only_uninterrupted_and_switched_traces_match():
    events = [(2, 1, "late-priority"), (2, 0, "early-priority"), (5, 0, "later")]
    reference_trace = []
    reference = PortableHybridABM(
        step_size=1, callback_registry=make_registry(reference_trace)
    )
    schedule_events(reference, events)
    reference.run_before(3)
    reference.run_before(6)

    source_trace = []
    source = PortableHybridABM(
        step_size=1, callback_registry=make_registry(source_trace)
    )
    schedule_events(source, events)
    source.run_before(3)

    target_trace = []
    target = PortableMasonEventScheduler.from_state(
        mesa_event_only_to_mason(source.export_state()),
        make_registry(target_trace),
        run_id="pair-run",
    )
    target.run_before(6)

    assert source_trace + target_trace == reference_trace


def test_mason_to_mesa_rejects_recurring_events():
    registry = make_registry([])
    source = PortableMasonEventScheduler(registry)
    source.schedule_registered_every(2, "record", {"label": "recurring"})
    source.run_before(1)

    with pytest.raises(ValueError, match="recurring events"):
        mason_event_to_mesa_event_only(source.export_state())


def test_mesa_to_mason_rejects_recurring_processes():
    class Process:
        name = "process"
        stage = 0
        state_schema_version = "process-v1"

        def step(self, _context):
            pass

        def export_state(self):
            return {}

        def import_state(self, _state):
            pass

    source = PortableHybridABM(step_size=1, callback_registry=make_registry([]))
    source.register(Process())
    source.run_before(1)

    with pytest.raises(ValueError, match="recurring processes"):
        mesa_event_only_to_mason(source.export_state())


def test_event_only_translation_preserves_cancelled_and_rescheduled_queue_state():
    source_trace = []
    registry = make_registry(source_trace)
    source = PortableMasonEventScheduler(registry)
    source.bind_run_identity("pair-run")
    cancelled = source.schedule_portable_at(8, "record", {"label": "cancel"})
    moved = source.schedule_portable_at(7, "record", {"label": "moved"}, priority=3)
    source.schedule_portable_at(4, "record", {"label": "stable"}, priority=0)
    assert source.cancel_portable(cancelled) is True
    source.reschedule_portable(moved, 4, priority=-1)
    source.run_before(2)

    state = source.export_state()
    target_trace = []
    target = PortableHybridABM(
        step_size=1, callback_registry=make_registry(target_trace)
    )
    target.bind_run_identity("pair-run")
    target.import_state(mason_event_to_mesa_event_only(state))
    restored = target.export_state()

    assert restored["now"] == state["now"]
    assert restored["next_event_id"] == state["next_event_id"]
    assert restored["next_sequence"] == state["next_sequence"]
    assert [
        (event["time"], event["priority"], event["sequence"], event["callback"])
        for event in restored["events"]
    ] == [
        (event["time"], event["priority"], event["sequence"], event["callback"])
        for event in state["events"]
    ]
    target.run_before(6)
    assert source_trace + target_trace == [(4, "moved"), (4, "stable")]


@settings(max_examples=30, deadline=None)
@given(
    events=st.lists(
        st.tuples(
            st.integers(min_value=0, max_value=10),
            st.integers(min_value=-2, max_value=2),
            st.text(min_size=1, max_size=8),
        ),
        min_size=1,
        max_size=12,
    ),
    switch_tick=st.integers(min_value=0, max_value=5),
    final_tick=st.integers(min_value=6, max_value=12),
)
def test_mason_to_mesa_property_trace_equivalence(events, switch_tick, final_tick):
    assume(final_tick > switch_tick)
    labels = [f"{index}:{item[2]}" for index, item in enumerate(events)]
    normalized = [
        (time, priority, labels[index])
        for index, (time, priority, _) in enumerate(events)
    ]
    reference_trace = []
    reference = PortableMasonEventScheduler(make_registry(reference_trace))
    schedule_events(reference, normalized)
    reference.run_before(final_tick)

    source_trace = []
    source = PortableMasonEventScheduler(make_registry(source_trace))
    schedule_events(source, normalized)
    source.run_before(switch_tick)

    target_trace = []
    target = PortableHybridABM(
        step_size=1, callback_registry=make_registry(target_trace)
    )
    target.bind_run_identity("pair-run")
    target.import_state(mason_event_to_mesa_event_only(source.export_state()))
    target.run_before(final_tick)

    assert source_trace + target_trace == reference_trace


@settings(max_examples=30, deadline=None)
@given(
    events=st.lists(
        st.tuples(
            st.integers(min_value=0, max_value=10),
            st.integers(min_value=-2, max_value=2),
            st.text(min_size=1, max_size=8),
        ),
        min_size=1,
        max_size=12,
    ),
    switch_tick=st.integers(min_value=0, max_value=5),
    final_tick=st.integers(min_value=6, max_value=12),
)
def test_mesa_to_mason_property_trace_equivalence(events, switch_tick, final_tick):
    assume(final_tick > switch_tick)
    labels = [f"{index}:{item[2]}" for index, item in enumerate(events)]
    normalized = [
        (time, priority, labels[index])
        for index, (time, priority, _) in enumerate(events)
    ]
    reference_trace = []
    reference = PortableHybridABM(
        step_size=1, callback_registry=make_registry(reference_trace)
    )
    schedule_events(reference, normalized)
    reference.run_before(final_tick)

    source_trace = []
    source = PortableHybridABM(
        step_size=1, callback_registry=make_registry(source_trace)
    )
    schedule_events(source, normalized)
    source.run_before(switch_tick)

    target_trace = []
    target_registry = make_registry(target_trace)
    target = PortableMasonEventScheduler.from_state(
        mesa_event_only_to_mason(source.export_state()),
        target_registry,
        run_id="pair-run",
    )
    target.run_before(final_tick)

    assert source_trace + target_trace == reference_trace


def test_event_only_mesa_to_mason_preserves_cancelled_and_rescheduled_queue_state():
    source_trace = []
    source = PortableHybridABM(
        step_size=1, callback_registry=make_registry(source_trace)
    )
    source.bind_run_identity("pair-run")
    cancelled = source.schedule_portable_at(8, "record", {"label": "cancel"})
    moved = source.schedule_portable_at(7, "record", {"label": "moved"}, priority=3)
    source.schedule_portable_at(4, "record", {"label": "stable"}, priority=0)
    assert source.cancel_portable(cancelled) is True
    source.reschedule_portable(moved, 4, priority=-1)
    source.run_before(2)

    state = source.export_state()
    target_trace = []
    target = PortableMasonEventScheduler.from_state(
        mesa_event_only_to_mason(state),
        make_registry(target_trace),
        run_id="pair-run",
    )
    restored = target.export_state()

    assert restored["now"] == state["now"]
    assert restored["next_event_id"] == state["next_event_id"]
    assert restored["next_sequence"] == state["next_sequence"]
    assert [
        (event["time"], event["priority"], event["sequence"], event["callback"])
        for event in restored["events"]
    ] == [
        (
            event["time"],
            event["priority"],
            event["sequence"],
            {**event["callback"]},
        )
        for event in state["events"]
    ]
    target.run_before(6)
    assert source_trace + target_trace == [(4, "moved"), (4, "stable")]


def test_mason_to_mesa_rejects_nonportable_callback_payload_keys():
    source = PortableMasonEventScheduler(make_registry([]))
    source.bind_run_identity("pair-run")
    source.schedule_portable_at(3, "record", {"label": "event"})
    state = source.export_state()
    state["events"][0]["callback"]["payload"] = {"nested": {1: "invalid"}}

    with pytest.raises(ValueError, match="non-string object key"):
        mason_event_to_mesa_event_only(state)


def test_portable_event_reference_survives_scheduler_replacement_and_reschedule():
    source_trace = []
    source = PortableMasonEventScheduler(make_registry(source_trace))
    source.bind_run_identity("portable-ref-run")
    reference = source.schedule_portable_at(
        9, "record", {"label": "survives"}, priority=2
    )
    source.run_before(2)

    target_trace = []
    target = PortableHybridABM(
        step_size=1, callback_registry=make_registry(target_trace)
    )
    target.bind_run_identity("portable-ref-run")
    target.import_state(mason_event_to_mesa_event_only(source.export_state()))

    target.reschedule_portable(reference, 4, priority=-1)
    target.run_before(5)

    assert source_trace + target_trace == [(4, "survives")]
    assert target_trace == [(4, "survives")]


def test_portable_event_reference_rejects_a_different_logical_run():
    source = PortableMasonEventScheduler(make_registry([]))
    source.bind_run_identity("source-run")
    reference = source.schedule_portable_at(5, "record", {"label": "event"})

    with pytest.raises(ValueError, match="another run"):
        source.cancel_portable(type(reference)("different-run", reference.event_id))


def test_portable_mason_recurring_callback_receives_stable_reference():
    observed = []
    registry = CallbackRegistry()
    registry.register(
        "recurring",
        "recurring-v1",
        lambda _payload: lambda reference, time: observed.append((reference, time)),
    )
    scheduler = PortableMasonEventScheduler(registry)
    scheduler.bind_run_identity("recurring-run")
    reference = scheduler.schedule_portable_every(2, "recurring", start_time=1)

    scheduler.run_before(6)
    assert observed == [(reference, 1), (reference, 3), (reference, 5)]
    assert scheduler.cancel_portable(reference) is True
    scheduler.run_before(9)
    assert observed == [(reference, 1), (reference, 3), (reference, 5)]
