"""End-to-end runtime tests for approved portable scheduler-pair contracts."""

# ruff: noqa: I001

from __future__ import annotations

import pytest

from callback_registry import CallbackRegistry
from checkpointing import StateCodecRegistry
from fixed_step_scheduler_adapter import build_fixed_step_registration
from fixed_step_mason_event_pump import (
    build_fixed_step_mason_event_pump_registration,
)
from engine_hybrid_scheduler_adapter import build_engine_hybrid_registration
from mason_event_scheduler_adapter import build_mason_event_registration
from mesa_hybrid_scheduler_adapter import build_mesa_hybrid_registration
from portable_scheduler_contracts import (
    PortableEventRef,
    RECURRING_PROCESS_PROTOCOL_VERSION,
)
from scheduler_pair_translators import (
    build_restricted_scheduler_switching,
    build_restricted_scheduler_transfer_profiles,
    fixed_step_event_pump_to_mason,
    mason_event_to_fixed_step_event_pump,
)
from scheduler_switch_compatibility import SwitchCompatibilityMatrix
from scheduler_transfer import SchedulerTransferProfile
from scheduler_runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)


class CounterCodec:
    component_id = "counter"
    schema_version = "counter-state-v1"

    def encode(self, state):
        return {
            "value": state["value"],
            "trace": list(state["trace"]),
            "event_refs": list(state.get("event_refs", [])),
        }

    def decode(self, payload):
        return {
            "value": payload["value"],
            "trace": list(payload["trace"]),
            "event_refs": list(payload.get("event_refs", [])),
        }


def export_model(state):
    return {
        "counter": {
            "value": state["value"],
            "trace": list(state["trace"]),
            "event_refs": list(state.get("event_refs", [])),
        }
    }


def restore_model(decoded):
    state = decoded["counter"]
    return {
        "value": state["value"],
        "trace": list(state["trace"]),
        "fail_callback_registry": state.get("fail_callback_registry", False),
        "fail_process_provider": state.get("fail_process_provider", False),
        "fail_callback_resolution": state.get("fail_callback_resolution", False),
        "fail_event_provider": state.get("fail_event_provider", False),
        "fail_process_import": state.get("fail_process_import", False),
        "target_side_effect": state.get("target_side_effect"),
        "event_refs": list(state.get("event_refs", [])),
    }


def inject_target_side_effect(run_context):
    effect = run_context.simulation_state.get("target_side_effect")
    if effect == "model":
        run_context.simulation_state["value"] += 1000
    elif effect == "rng":
        run_context.rng.stream("switch-side-effect", 1).next_uint64()
    elif effect == "history":
        run_context.history_recorder.record_model_event(
            3, "injected_target_history_mutation", {}
        )


def restore_model_with_flags(decoded, **flags):
    model = restore_model(decoded)
    model.update(flags)
    return model


def make_runtime_for_pair(source_id, target_id):
    if {source_id, target_id} in (
        {"mason_event", "mesa_hybrid_abm"},
        {"mason_event", "engine_hybrid"},
        {"mason_event", "fixed_step"},
    ):
        return make_event_runtime(source_id)
    return make_process_runtime(source_id)


def make_callback_registry(run_context):
    if run_context.simulation_state.get("fail_callback_registry"):
        raise RuntimeError("injected target callback registry failure")
    inject_target_side_effect(run_context)
    registry = CallbackRegistry()

    def record_factory(payload):
        if run_context.simulation_state.get("fail_callback_resolution"):
            raise RuntimeError("injected target callback restore failure")
        amount = payload["amount"]

        def record(event_ref, time):
            if not isinstance(event_ref, PortableEventRef):
                raise TypeError("portable callbacks must receive PortableEventRef")
            model = run_context.simulation_state
            model["value"] += amount
            model["trace"].append([time, event_ref.run_id, event_ref.event_id])
            if payload.get("enqueue_same_tick_forever"):
                model["event_scheduler"].schedule_portable_at(
                    time,
                    "record",
                    {"amount": amount, "enqueue_same_tick_forever": True},
                    priority=0,
                )
            elif payload.get("enqueue_same_tick"):
                scheduler = model["event_scheduler"]
                scheduler.schedule_portable_at(
                    time, "record", {"amount": 2}, priority=-1
                )
                scheduler.schedule_portable_at(
                    time + 1, "record", {"amount": 3}, priority=-2
                )
            run_context.history_recorder.record_model_event(
                time, "portable_event_fired", {"event_id": event_ref.event_id}
            )

        return record

    registry.register("record", "portable-record-v1", record_factory)
    return registry


def event_provider(context, scheduler):
    if context.simulation_state.get("fail_event_provider"):
        return
    context.simulation_state["event_scheduler"] = scheduler
    if context.simulation_state.get("pump_guard_case"):
        scheduler.schedule_portable_at(
            0,
            "record",
            {"amount": 1, "enqueue_same_tick_forever": True},
            priority=0,
        )
        return
    if context.simulation_state.get("event_lifecycle_case"):
        first = scheduler.schedule_portable_at(3, "record", {"amount": 1}, priority=0)
        cancelled = scheduler.schedule_portable_at(
            5, "record", {"amount": 100}, priority=0
        )
        moved = scheduler.schedule_portable_at(6, "record", {"amount": 2}, priority=1)
        assert scheduler.cancel_portable(cancelled) is True
        scheduler.reschedule_portable(moved, 7, priority=-2)
        context.simulation_state["event_refs"] = [
            first.to_record(),
            moved.to_record(),
        ]
        return
    if context.simulation_state.get("pump_contract_case"):
        scheduler.schedule_portable_at(
            3, "record", {"amount": 1, "enqueue_same_tick": True}, priority=0
        )
        scheduler.schedule_portable_at(3, "record", {"amount": 10}, priority=0)
        scheduler.schedule_portable_at(3, "record", {"amount": 20}, priority=1)
        scheduler.schedule_portable_every(
            2, "record", {"amount": 5}, start_time=4, priority=0
        )
        return
    scheduler.schedule_portable_at(3, "record", {"amount": 1}, priority=0)
    scheduler.schedule_portable_at(5, "record", {"amount": 1}, priority=0)


def process_provider(run_context):
    inject_target_side_effect(run_context)
    if run_context.simulation_state.get("fail_process_provider"):
        raise RuntimeError("injected target process provider failure")
    return [CounterProcess(run_context)]


def mesa_event_provider(context, scheduler):
    event_provider(context, scheduler)


def mesa_process_provider(run_context, scheduler):
    for process in process_provider(run_context):
        scheduler.register(process)


class CounterProcess:
    name = "counter"
    stage = 0
    state_schema_version = "counter-process-state-v1"
    process_protocol_version = RECURRING_PROCESS_PROTOCOL_VERSION

    def __init__(self, run_context):
        self._context = run_context
        self.steps = 0

    def step(self, context):
        self._context.history_recorder.record_model_event(
            context.tick, "process_step", {"step_index": context.step_index}
        )
        self._context.simulation_state["value"] += 1
        self._context.simulation_state["trace"].append(
            [context.tick, self._context.run_id, "process"]
        )
        self.steps += 1

    def export_state(self):
        return {"steps": self.steps}

    def import_state(self, state):
        if self._context.simulation_state.get("fail_process_import"):
            raise RuntimeError("injected target process restore failure")
        self.steps = state["steps"]


def engine_event_provider(context, scheduler):
    event_provider(context, scheduler)


def build_sw_d15_candidate_switching_for_tests():
    """Test-only activation of SW-D15 candidates; never a product opt-in factory."""
    profiles = build_restricted_scheduler_transfer_profiles()
    evidence = (
        "implementations/python/tests/test_mason_fixed_step_event_pair_semantics.py",
        "implementations/python/tests/test_scheduler_pair_runtime_contracts.py",
        "SW-D15 candidate test harness only",
    )
    profiles.register(
        SchedulerTransferProfile(
            "mason_event",
            "fixed_step",
            "mason-fixed-step-event-pump-test-candidate-v1",
            "mason-event-queue-v2",
            "fixed-step-state-v2",
            mason_event_to_fixed_step_event_pump,
            evidence,
        )
    )
    profiles.register(
        SchedulerTransferProfile(
            "fixed_step",
            "mason_event",
            "fixed-step-mason-event-pump-test-candidate-v1",
            "fixed-step-state-v2",
            "mason-event-queue-v2",
            fixed_step_event_pump_to_mason,
            evidence,
        )
    )
    matrix = SwitchCompatibilityMatrix()
    for profile in profiles.profiles:
        matrix.assess(
            profile.source_scheduler_id,
            profile.target_scheduler_id,
            "SUPPORTED",
            feature_profile=profile.profile_id,
            evidence_refs=profile.evidence_refs,
        )
    return profiles, matrix


def make_event_runtime(source_id, *, max_events_per_tick=100_000):
    registry = SchedulerRegistry(default_scheduler_id=source_id)
    registry.register(
        build_mason_event_registration(
            event_provider, callback_registry_factory=make_callback_registry
        )
    )
    registry.register(
        build_fixed_step_mason_event_pump_registration(
            event_provider,
            make_callback_registry,
            max_events_per_tick=max_events_per_tick,
        )
    )
    registry.register(
        build_mesa_hybrid_registration(
            mesa_event_provider,
            callback_registry_factory=make_callback_registry,
        )
    )
    registry.register(
        build_engine_hybrid_registration(
            engine_event_provider,
            callback_registry_factory=make_callback_registry,
        )
    )
    # Candidate profiles are activated only inside this test harness.
    profiles, matrix = build_sw_d15_candidate_switching_for_tests()
    runtime = SchedulerRuntime(
        registry, transfer_profiles=profiles, compatibility_matrix=matrix
    )
    return runtime


def make_process_runtime(source_id):
    registry = SchedulerRegistry(default_scheduler_id=source_id)
    registry.register(build_fixed_step_registration(process_provider))
    registry.register(
        build_mesa_hybrid_registration(
            mesa_process_provider,
            callback_registry_factory=lambda _context: CallbackRegistry(),
        )
    )
    profiles, matrix = build_restricted_scheduler_switching()
    runtime = SchedulerRuntime(
        registry, transfer_profiles=profiles, compatibility_matrix=matrix
    )
    return runtime


def execute_switch(runtime, source_id, target_id, *, initial_state=None):
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state=initial_state
        or {
            "value": 0,
            "trace": [],
            "fail_callback_registry": False,
            "fail_process_provider": False,
        },
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)
    record = runtime._record(created.run_id)
    record.context.rng.stream("contract-test", 1).next_uint64()
    rng_before = record.context.rng.to_snapshot_json()

    result = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=restore_model,
    )
    assert result.outcome == "switched"
    assert result.resulting_scheduler_id == target_id
    assert runtime._record(created.run_id).context.rng.to_snapshot_json() == rng_before

    runtime.advance_run(created.run_id, 6)
    record = runtime._record(created.run_id)
    return created.run_id, record


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [
        ("mason_event", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "mason_event"),
        ("mason_event", "engine_hybrid"),
        ("engine_hybrid", "mason_event"),
    ],
)
def test_event_pair_runtime_switch_preserves_refs_model_rng_and_history(
    source_id, target_id
):
    runtime = make_event_runtime(source_id)
    run_id, record = execute_switch(runtime, source_id, target_id)

    assert record.context.simulation_state["value"] == 2
    assert record.context.simulation_state["trace"] == [
        [3, run_id, 1],
        [5, run_id, 2],
    ]
    model_events = [
        item for item in record.history.records if item.kind == "model_event"
    ]
    assert [item.payload["event_type"] for item in model_events] == [
        "portable_event_fired",
        "portable_event_fired",
    ]
    assert [item.payload["data"]["event_id"] for item in model_events] == [1, 2]
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_id, target_id]


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [("mason_event", "fixed_step"), ("fixed_step", "mason_event")],
)
def test_mason_fixed_step_event_pump_preserves_same_tick_recurring_and_history(
    source_id, target_id
):
    runtime = make_event_runtime(source_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "pump_contract_case": True,
            "fail_callback_registry": False,
            "fail_process_provider": False,
            "fail_callback_resolution": False,
            "fail_event_provider": False,
            "fail_process_import": False,
            "target_side_effect": None,
        },
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)
    boundary_queue = (
        runtime._record(created.run_id)
        .context.simulation_state["event_scheduler"]
        .export_state()
    )
    assert boundary_queue["now"] == 3
    assert any(event["time"] == 3 for event in boundary_queue["events"])

    result = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=restore_model,
    )
    assert result.outcome == "switched"
    runtime.advance_run(created.run_id, 5)

    record = runtime._record(created.run_id)
    recurring = next(
        event
        for event in record.context.simulation_state["event_scheduler"].export_state()[
            "events"
        ]
        if event["event_id"] == 4
    )
    assert recurring["generation"] == 1
    assert recurring["interval"] == 2
    assert recurring["time"] == 6
    runtime.advance_run(created.run_id, 7)

    record = runtime._record(created.run_id)
    assert record.context.simulation_state["value"] == 46
    assert [
        (item[0], item[2]) for item in record.context.simulation_state["trace"]
    ] == [
        (3, 1),
        (3, 5),
        (3, 2),
        (3, 3),
        (4, 6),
        (4, 4),
        (6, 4),
    ]
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_id, target_id]
    assert [
        item.payload["data"]["event_id"]
        for item in record.history.records
        if item.kind == "model_event"
        and item.payload["event_type"] == "portable_event_fired"
    ] == [1, 5, 2, 3, 6, 4, 4]


def test_mason_fixed_step_event_pump_dispatch_guard_fails_stop_without_dropping_work():
    runtime = make_event_runtime("fixed_step", max_events_per_tick=2)
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "pump_guard_case": True,
            "fail_callback_registry": False,
            "fail_process_provider": False,
            "fail_callback_resolution": False,
            "fail_event_provider": False,
            "fail_process_import": False,
            "target_side_effect": None,
        },
    )
    runtime.start_run(created.run_id)
    fixed_step_scheduler = runtime._record(created.run_id).backend._scheduler
    assert fixed_step_scheduler is not None
    with pytest.raises(RuntimeError, match="dispatch limit exceeded"):
        runtime.advance_run(created.run_id, 1)

    record = runtime._record(created.run_id)
    event_scheduler = record.context.simulation_state["event_scheduler"]
    assert fixed_step_scheduler.failed is True
    assert event_scheduler.failed is True
    assert event_scheduler.pending_count == 1
    assert record.context.simulation_state["value"] == 2


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [("mason_event", "fixed_step"), ("fixed_step", "mason_event")],
)
def test_mason_fixed_step_repeated_switches_match_uninterrupted_trace(
    source_id, target_id
):
    baseline_runtime = make_event_runtime(source_id)
    baseline = baseline_runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "pump_contract_case": True,
            "fail_callback_registry": False,
            "fail_process_provider": False,
            "fail_callback_resolution": False,
            "fail_event_provider": False,
            "fail_process_import": False,
            "target_side_effect": None,
        },
    )
    baseline_runtime.start_run(baseline.run_id)
    baseline_runtime.advance_run(baseline.run_id, 7)
    baseline_trace = baseline_runtime._record(baseline.run_id).context.simulation_state[
        "trace"
    ]

    runtime = make_event_runtime(source_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "pump_contract_case": True,
            "fail_callback_registry": False,
            "fail_process_provider": False,
            "fail_callback_resolution": False,
            "fail_event_provider": False,
            "fail_process_import": False,
            "target_side_effect": None,
        },
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)
    first = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=restore_model,
    )
    assert first.outcome == "switched"
    runtime.advance_run(created.run_id, 4)
    second = runtime.switch_scheduler(
        created.run_id,
        source_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=restore_model,
    )
    assert second.outcome == "switched"
    runtime.advance_run(created.run_id, 7)

    record = runtime._record(created.run_id)
    assert [
        (item[0], item[2]) for item in record.context.simulation_state["trace"]
    ] == [(item[0], item[2]) for item in baseline_trace]
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_id, target_id, source_id]


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [("mason_event", "fixed_step"), ("fixed_step", "mason_event")],
)
def test_mason_fixed_step_switch_preserves_active_and_quiescent_status(
    source_id, target_id
):
    runtime = make_event_runtime(source_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "fail_callback_registry": False,
            "fail_process_provider": False,
            "fail_callback_resolution": False,
            "fail_event_provider": False,
            "fail_process_import": False,
            "target_side_effect": None,
        },
    )
    record = runtime._record(created.run_id)
    assert record.backend.completion_status == "active"
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 7)
    assert record.backend.completion_status == "quiescent"

    result = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=restore_model,
    )
    assert result.outcome == "switched"
    assert record.backend.completion_status == "quiescent"
    assert record.history.active_scheduler == target_id


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [("mason_event", "fixed_step"), ("fixed_step", "mason_event")],
)
def test_mason_fixed_step_preserves_portable_refs_for_cancel_and_reschedule(
    source_id, target_id
):
    state = {
        "value": 0,
        "trace": [],
        "event_lifecycle_case": True,
        "fail_callback_registry": False,
        "fail_process_provider": False,
        "fail_callback_resolution": False,
        "fail_event_provider": False,
        "fail_process_import": False,
        "target_side_effect": None,
    }
    baseline_runtime = make_event_runtime(source_id)
    baseline = baseline_runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={**state, "trace": []},
    )
    baseline_runtime.start_run(baseline.run_id)
    baseline_runtime.advance_run(baseline.run_id, 3)
    baseline_state = baseline_runtime._record(baseline.run_id).context.simulation_state
    baseline_ref = PortableEventRef.from_record(baseline_state["event_refs"][1])
    baseline_state["event_scheduler"].reschedule_portable(baseline_ref, 8, priority=-3)
    baseline_runtime.advance_run(baseline.run_id, 9)
    baseline_trace = list(
        baseline_runtime._record(baseline.run_id).context.simulation_state["trace"]
    )

    runtime = make_event_runtime(source_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723), initial_state=state
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)
    result = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=restore_model,
    )
    assert result.outcome == "switched"
    active_state = runtime._record(created.run_id).context.simulation_state
    moved_ref = PortableEventRef.from_record(active_state["event_refs"][1])
    active_state["event_scheduler"].reschedule_portable(moved_ref, 8, priority=-3)
    runtime.advance_run(created.run_id, 9)

    record = runtime._record(created.run_id)
    assert (
        [(item[0], item[2]) for item in record.context.simulation_state["trace"]]
        == [(item[0], item[2]) for item in baseline_trace]
        == [(3, 1), (8, 3)]
    )
    assert all(
        item[1] == created.run_id for item in record.context.simulation_state["trace"]
    )
    assert all(item[1] == baseline.run_id for item in baseline_trace)
    assert record.context.simulation_state["value"] == 3


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [("mason_event", "fixed_step"), ("fixed_step", "mason_event")],
)
def test_mason_fixed_step_event_pump_checkpoint_restore_continues_same_run(
    source_id, target_id
):
    runtime = make_event_runtime(source_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "pump_contract_case": True,
            "fail_callback_registry": False,
            "fail_process_provider": False,
            "fail_callback_resolution": False,
            "fail_event_provider": False,
            "fail_process_import": False,
            "target_side_effect": None,
        },
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)
    switched = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=restore_model,
    )
    assert switched.outcome == "switched"
    runtime.pause_run(created.run_id)
    model_state = runtime._record(created.run_id).context.simulation_state
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_components={"counter": model_state},
    )

    restored_runtime = make_event_runtime(target_id)
    restored = restored_runtime.restore_checkpoint(
        checkpoint,
        config=RunConfig(scheduler_id=target_id, rng_seed=81723),
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_factory=restore_model,
    )
    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 7)

    record = restored_runtime._record(restored.run_id)
    assert restored.run_id == created.run_id
    assert record.scheduler_id == target_id
    assert [
        (item[0], item[1], item[2]) for item in record.context.simulation_state["trace"]
    ] == [
        (3, restored.run_id, 1),
        (3, restored.run_id, 5),
        (3, restored.run_id, 2),
        (3, restored.run_id, 3),
        (4, restored.run_id, 6),
        (4, restored.run_id, 4),
        (6, restored.run_id, 4),
    ]
    assert record.history.run_id == created.run_id
    assert record.history.active_scheduler == target_id


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [
        ("fixed_step", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "fixed_step"),
    ],
)
def test_recurring_process_pair_runtime_switch_preserves_model_rng_and_history(
    source_id, target_id
):
    runtime = make_process_runtime(source_id)
    run_id, record = execute_switch(runtime, source_id, target_id)

    assert record.context.simulation_state["value"] == 6
    assert record.context.simulation_state["trace"] == [
        [tick, run_id, "process"] for tick in range(6)
    ]
    process_events = [
        item
        for item in record.history.records
        if item.kind == "model_event" and item.payload["event_type"] == "process_step"
    ]
    assert [item.tick for item in process_events] == list(range(6))
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_id, target_id]


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [
        ("mason_event", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "mason_event"),
    ],
)
def test_event_pair_target_initialization_failure_rolls_back_to_source_segment(
    source_id, target_id
):
    runtime = make_event_runtime(source_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "fail_callback_registry": False,
            "fail_process_provider": False,
        },
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)

    result = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=lambda decoded: {
            "value": decoded["counter"]["value"],
            "trace": list(decoded["counter"]["trace"]),
            "fail_callback_registry": True,
            "fail_process_provider": False,
        },
    )

    assert result.outcome == "failed"
    record = runtime._record(created.run_id)
    assert record.scheduler_id == source_id
    assert record.backend.current_time == 3
    assert record.history.active_scheduler == source_id
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_id]

    runtime.advance_run(created.run_id, 6)
    assert record.context.simulation_state["value"] == 2
    assert record.context.simulation_state["trace"] == [
        [3, created.run_id, 1],
        [5, created.run_id, 2],
    ]
    assert any(
        item.kind == "switch_attempt" and item.payload["outcome"] == "failed"
        for item in record.history.records
    )


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [
        ("fixed_step", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "fixed_step"),
    ],
)
def test_recurring_process_pair_target_initialization_failure_rolls_back(
    source_id, target_id
):
    runtime = make_process_runtime(source_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "fail_callback_registry": False,
            "fail_process_provider": False,
        },
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)

    result = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=lambda decoded: {
            "value": decoded["counter"]["value"],
            "trace": list(decoded["counter"]["trace"]),
            "fail_callback_registry": False,
            "fail_process_provider": True,
        },
    )

    assert result.outcome == "failed"
    record = runtime._record(created.run_id)
    assert record.scheduler_id == source_id
    assert record.backend.current_time == 3
    assert record.history.active_scheduler == source_id
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_id]

    runtime.advance_run(created.run_id, 6)
    assert record.context.simulation_state["value"] == 6
    assert record.context.simulation_state["trace"] == [
        [tick, created.run_id, "process"] for tick in range(6)
    ]
    assert any(
        item.kind == "switch_attempt" and item.payload["outcome"] == "failed"
        for item in record.history.records
    )


def test_restricted_profile_factory_registers_only_the_six_reviewed_pairs():
    profiles = build_restricted_scheduler_transfer_profiles()
    assert {
        (item.source_scheduler_id, item.target_scheduler_id)
        for item in profiles.profiles
    } == {
        ("fixed_step", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "fixed_step"),
        ("mason_event", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "mason_event"),
        ("mason_event", "engine_hybrid"),
        ("engine_hybrid", "mason_event"),
    }
    assert ("mason_event", "fixed_step") not in {
        (item.source_scheduler_id, item.target_scheduler_id)
        for item in profiles.profiles
    }
    assert ("fixed_step", "mason_event") not in {
        (item.source_scheduler_id, item.target_scheduler_id)
        for item in profiles.profiles
    }

    runtime = SchedulerRuntime(SchedulerRegistry(), transfer_profiles=profiles)
    assert runtime.compatibility_matrix.supported_pairs() == ()


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [
        ("mason_event", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "mason_event"),
        ("mason_event", "engine_hybrid"),
        ("engine_hybrid", "mason_event"),
        ("mason_event", "fixed_step"),
        ("fixed_step", "mason_event"),
        ("fixed_step", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "fixed_step"),
    ],
)
@pytest.mark.parametrize("side_effect", ["model", "rng", "history"])
def test_all_restricted_pairs_reject_target_side_effects_and_keep_source_live(
    source_id, target_id, side_effect
):
    runtime = make_runtime_for_pair(source_id, target_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "fail_callback_registry": False,
            "fail_process_provider": False,
            "fail_callback_resolution": False,
            "fail_event_provider": False,
            "fail_process_import": False,
            "target_side_effect": None,
        },
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)
    record = runtime._record(created.run_id)
    rng_before = record.context.rng.to_snapshot_json()

    result = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=lambda decoded: restore_model_with_flags(
            decoded, target_side_effect=side_effect
        ),
    )

    assert result.outcome == "failed"
    assert record.scheduler_id == source_id
    assert record.history.active_scheduler == source_id
    assert record.context.rng.to_snapshot_json() == rng_before
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_id]
    assert not any(
        item.kind == "model_event"
        and item.payload["event_type"] == "injected_target_history_mutation"
        for item in record.history.records
    )

    runtime.advance_run(created.run_id, 6)
    if {source_id, target_id} in (
        {"mason_event", "mesa_hybrid_abm"},
        {"mason_event", "engine_hybrid"},
        {"mason_event", "fixed_step"},
    ):
        assert record.context.simulation_state["value"] == 2
        assert record.context.simulation_state["trace"] == [
            [3, created.run_id, 1],
            [5, created.run_id, 2],
        ]
    else:
        assert record.context.simulation_state["value"] == 6
        assert record.context.simulation_state["trace"] == [
            [tick, created.run_id, "process"] for tick in range(6)
        ]


@pytest.mark.parametrize(
    ("source_id", "target_id"),
    [
        ("mason_event", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "mason_event"),
        ("fixed_step", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "fixed_step"),
        ("mason_event", "fixed_step"),
        ("fixed_step", "mason_event"),
    ],
)
def test_all_restricted_pairs_rollback_target_import_failures(source_id, target_id):
    runtime = make_runtime_for_pair(source_id, target_id)
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state={
            "value": 0,
            "trace": [],
            "fail_callback_registry": False,
            "fail_process_provider": False,
            "fail_callback_resolution": False,
            "fail_event_provider": False,
            "fail_process_import": False,
            "target_side_effect": None,
        },
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)
    is_event_pair = {source_id, target_id} in (
        {"mason_event", "mesa_hybrid_abm"},
        {"mason_event", "engine_hybrid"},
    )
    if is_event_pair or {source_id, target_id} == {"mason_event", "fixed_step"}:
        target_flags = {
            "fail_event_provider": True,
            "fail_callback_resolution": True,
        }
    else:
        target_flags = {"fail_process_import": True}

    result = runtime.switch_scheduler(
        created.run_id,
        target_id,
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=lambda decoded: restore_model_with_flags(
            decoded, **target_flags
        ),
    )

    assert result.outcome == "failed"
    record = runtime._record(created.run_id)
    assert record.scheduler_id == source_id
    assert record.history.active_scheduler == source_id
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_id]

    runtime.advance_run(created.run_id, 6)
    if is_event_pair or {source_id, target_id} == {"mason_event", "fixed_step"}:
        assert record.context.simulation_state["value"] == 2
    else:
        assert record.context.simulation_state["value"] == 6


def test_opt_in_switching_factory_supports_only_the_six_reviewed_pairs():
    _profiles, matrix = build_restricted_scheduler_switching()
    assert {
        (entry.source_scheduler, entry.target_scheduler)
        for entry in matrix.supported_pairs()
    } == {
        ("fixed_step", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "fixed_step"),
        ("mason_event", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "mason_event"),
        ("mason_event", "engine_hybrid"),
        ("engine_hybrid", "mason_event"),
    }

    default_runtime = SchedulerRuntime(SchedulerRegistry())
    assert default_runtime.compatibility_matrix.supported_pairs() == ()
