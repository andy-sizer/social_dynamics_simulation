"""End-to-end runtime tests for approved portable scheduler-pair contracts."""

# ruff: noqa: I001

from __future__ import annotations

import pytest

from callback_registry import CallbackRegistry
from checkpointing import StateCodecRegistry
from fixed_step_scheduler_adapter import build_fixed_step_registration
from mason_event_scheduler_adapter import build_mason_event_registration
from mesa_hybrid_scheduler_adapter import build_mesa_hybrid_registration
from portable_scheduler_contracts import (
    PortableEventRef,
    RECURRING_PROCESS_PROTOCOL_VERSION,
)
from scheduler_pair_translators import (
    fixed_step_to_mesa_hybrid,
    mason_event_to_mesa_event_only,
    mesa_event_only_to_mason,
    mesa_hybrid_to_fixed_step,
)
from scheduler_runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)
from scheduler_transfer import (
    SchedulerTransferProfile,
    SchedulerTransferProfileRegistry,
)


class CounterCodec:
    component_id = "counter"
    schema_version = "counter-state-v1"

    def encode(self, state):
        return {
            "value": state["value"],
            "trace": list(state["trace"]),
            "fail_callback_registry": state.get("fail_callback_registry", False),
        }

    def decode(self, payload):
        return {
            "value": payload["value"],
            "trace": list(payload["trace"]),
            "fail_callback_registry": payload["fail_callback_registry"],
        }


def export_model(state):
    return {"counter": {"value": state["value"], "trace": list(state["trace"])}}


def restore_model(decoded):
    state = decoded["counter"]
    return {
        "value": state["value"],
        "trace": list(state["trace"]),
        "fail_callback_registry": state.get("fail_callback_registry", False),
    }


def make_callback_registry(run_context):
    if run_context.simulation_state.get("fail_callback_registry"):
        raise RuntimeError("injected target callback registry failure")
    registry = CallbackRegistry()

    def record_factory(payload):
        amount = payload["amount"]

        def record(event_ref, time):
            if not isinstance(event_ref, PortableEventRef):
                raise TypeError("portable callbacks must receive PortableEventRef")
            model = run_context.simulation_state
            model["value"] += amount
            model["trace"].append([time, event_ref.run_id, event_ref.event_id])
            run_context.history_recorder.record_model_event(
                time, "portable_event_fired", {"event_id": event_ref.event_id}
            )

        return record

    registry.register("record", "portable-record-v1", record_factory)
    return registry


def event_provider(_context, scheduler):
    scheduler.schedule_portable_at(3, "record", {"amount": 1}, priority=0)
    scheduler.schedule_portable_at(5, "record", {"amount": 1}, priority=0)


def process_provider(run_context):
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
        self.steps = state["steps"]


def make_event_runtime(source_id):
    registry = SchedulerRegistry(default_scheduler_id=source_id)
    registry.register(
        build_mason_event_registration(
            event_provider, callback_registry_factory=make_callback_registry
        )
    )
    registry.register(
        build_mesa_hybrid_registration(
            mesa_event_provider,
            callback_registry_factory=make_callback_registry,
        )
    )
    profiles = SchedulerTransferProfileRegistry()
    profiles.register(
        SchedulerTransferProfile(
            "mason_event",
            "mesa_hybrid_abm",
            "mason-mesa-portable-event-only-v1",
            "mason-event-queue-v2",
            "mesa-hybrid-continuation-v2",
            mason_event_to_mesa_event_only,
            ("test_mason_mesa_event_pair_semantics.py", "portable_event_ref-v1"),
        )
    )
    profiles.register(
        SchedulerTransferProfile(
            "mesa_hybrid_abm",
            "mason_event",
            "mesa-mason-portable-event-only-v1",
            "mesa-hybrid-continuation-v2",
            "mason-event-queue-v2",
            mesa_event_only_to_mason,
            ("test_mason_mesa_event_pair_semantics.py", "portable_event_ref-v1"),
        )
    )
    runtime = SchedulerRuntime(registry, transfer_profiles=profiles)
    evidence = ("test_mason_mesa_event_pair_semantics.py", "portable_event_ref-v1")
    runtime.compatibility_matrix.assess(
        "mason_event",
        "mesa_hybrid_abm",
        "SUPPORTED",
        feature_profile="mason-mesa-portable-event-only-v1",
        evidence_refs=evidence,
    )
    runtime.compatibility_matrix.assess(
        "mesa_hybrid_abm",
        "mason_event",
        "SUPPORTED",
        feature_profile="mesa-mason-portable-event-only-v1",
        evidence_refs=evidence,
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
    profiles = SchedulerTransferProfileRegistry()
    profiles.register(
        SchedulerTransferProfile(
            "fixed_step",
            "mesa_hybrid_abm",
            "fixed-mesa-neutral-process-v1",
            "fixed-step-state-v2",
            "mesa-hybrid-continuation-v2",
            fixed_step_to_mesa_hybrid,
            ("test_fixed_step_mesa_pair_semantics.py", "recurring_process-v1"),
        )
    )
    profiles.register(
        SchedulerTransferProfile(
            "mesa_hybrid_abm",
            "fixed_step",
            "mesa-fixed-neutral-process-v1",
            "mesa-hybrid-continuation-v2",
            "fixed-step-state-v2",
            mesa_hybrid_to_fixed_step,
            ("test_fixed_step_mesa_pair_semantics.py", "recurring_process-v1"),
        )
    )
    runtime = SchedulerRuntime(registry, transfer_profiles=profiles)
    evidence = ("test_fixed_step_mesa_pair_semantics.py", "recurring_process-v1")
    runtime.compatibility_matrix.assess(
        "fixed_step",
        "mesa_hybrid_abm",
        "SUPPORTED",
        feature_profile="fixed-mesa-neutral-process-v1",
        evidence_refs=evidence,
    )
    runtime.compatibility_matrix.assess(
        "mesa_hybrid_abm",
        "fixed_step",
        "SUPPORTED",
        feature_profile="mesa-fixed-neutral-process-v1",
        evidence_refs=evidence,
    )
    return runtime


def execute_switch(runtime, source_id, target_id, *, initial_state=None):
    created = runtime.create_run(
        RunConfig(scheduler_id=source_id, rng_seed=81723),
        initial_state=initial_state
        or {"value": 0, "trace": [], "fail_callback_registry": False},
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


def test_event_pair_target_initialization_failure_rolls_back_to_source_segment():
    runtime = make_event_runtime("mason_event")
    created = runtime.create_run(
        RunConfig(scheduler_id="mason_event", rng_seed=81723),
        initial_state={"value": 0, "trace": [], "fail_callback_registry": False},
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)

    result = runtime.switch_scheduler(
        created.run_id,
        "mesa_hybrid_abm",
        state_codecs=StateCodecRegistry([CounterCodec()]),
        model_state_exporter=export_model,
        model_state_factory=lambda decoded: {
            "value": decoded["counter"]["value"],
            "trace": list(decoded["counter"]["trace"]),
            "fail_callback_registry": True,
        },
    )

    assert result.outcome == "failed"
    record = runtime._record(created.run_id)
    assert record.scheduler_id == "mason_event"
    assert record.backend.current_time == 3
    assert record.history.active_scheduler == "mason_event"
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == ["mason_event"]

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
