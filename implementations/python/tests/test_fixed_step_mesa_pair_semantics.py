"""Restricted semantic probes for fixed-step and Mesa hybrid continuation."""

import pytest
from hypothesis import assume, given, settings
from hypothesis import strategies as st

from callback_registry import CallbackRegistry
from fixed_step_abm import FixedStepABM
from portable_hybrid_abm import PortableHybridABM


class DualStepProcess:
    """A process accepting both scheduler context types with identical semantics."""

    state_schema_version = "dual-step-process-v1"

    def __init__(self, name, stage, shared_trace=None):
        self.name = name
        self.stage = stage
        self.value = 0
        self.trace = []
        self.shared_trace = shared_trace

    def step(self, context):
        tick = getattr(context, "tick", getattr(context, "time", None))
        if tick is None:
            raise TypeError("step context must expose tick or time")
        self.value += 1
        self.trace.append((tick, self.value))
        if self.shared_trace is not None:
            self.shared_trace.append((tick, self.name))

    def export_state(self):
        return {"value": self.value}

    def import_state(self, state):
        self.value = state["value"]


def fixed_to_mesa_state(source_state):
    """Translate only event-free unit-step fixed-step state to Mesa state."""
    if not source_state["started"] or source_state["failed"]:
        raise ValueError("source must be started and healthy")
    tick = source_state["tick"]
    processes = source_state["processes"]
    count = len(processes)
    if count == 0:
        raise ValueError("fixture requires at least one process")
    by_registration = sorted(processes, key=lambda item: item["registration_order"])
    if [item["registration_order"] for item in by_registration] != list(range(count)):
        raise ValueError("process registration order must be contiguous")
    execution_order = sorted(
        by_registration, key=lambda item: (item["stage"], item["registration_order"])
    )
    sequence_by_registration = {
        item["registration_order"]: count * tick + rank
        for rank, item in enumerate(execution_order)
    }
    mesa_processes = []
    for item in by_registration:
        order = item["registration_order"]
        mesa_processes.append(
            {
                "process_id": order + 1,
                "name": item["name"],
                "stage": item["stage"],
                "registration_order": order,
                "step_index": tick,
                "state_schema_version": item["state_schema_version"],
                "state": item["state"],
                "next_activation": {
                    "time": tick,
                    "priority": item["stage"],
                    "sequence": sequence_by_registration[order],
                    "generation": tick,
                },
            }
        )
    return {
        "schema_version": PortableHybridABM.STATE_SCHEMA_VERSION,
        "now": tick,
        "step_size": 1,
        "started": True,
        "next_event_id": 1,
        "next_sequence": count * (tick + 1),
        "processes": mesa_processes,
        "events": [],
    }


def mesa_to_fixed_state(source_state):
    """Translate only event-free unit-step Mesa state with no event history."""
    if source_state["step_size"] != 1:
        raise ValueError("restricted translation requires step_size=1")
    if not source_state["started"]:
        raise ValueError("source must be started")
    if source_state["events"]:
        raise ValueError("restricted translation does not support pending events")
    tick = source_state["now"]
    processes = source_state["processes"]
    count = len(processes)
    if count == 0:
        raise ValueError("fixture requires at least one process")
    if source_state["next_sequence"] != count * (tick + 1):
        raise ValueError("event scheduling history cannot be ruled out")
    for item in processes:
        activation = item["next_activation"]
        if (
            item["step_index"] != tick
            or activation is None
            or activation["time"] != tick
            or activation["generation"] != tick
            or activation["priority"] != item["stage"]
        ):
            raise ValueError("Mesa activation state is not aligned to fixed ticks")
    fixed_processes = [
        {
            "name": item["name"],
            "stage": item["stage"],
            "registration_order": item["registration_order"],
            "state_schema_version": item["state_schema_version"],
            "state": item["state"],
        }
        for item in sorted(
            processes, key=lambda item: (item["stage"], item["registration_order"])
        )
    ]
    return {
        "schema_version": "fixed-step-state-v1",
        "tick": tick,
        "started": True,
        "failed": False,
        "processes": fixed_processes,
    }


def make_processes():
    # Deliberately register in an order different from stage execution order.
    return [
        DualStepProcess("late-stage", stage=10),
        DualStepProcess("early-stage", stage=0),
    ]


def test_fixed_to_mesa_uninterrupted_and_switched_traces_match():
    reference_processes = make_processes()
    reference = FixedStepABM()
    for process in reference_processes:
        reference.register(process)
    reference.run(7)

    source_processes = make_processes()
    source = FixedStepABM()
    for process in source_processes:
        source.register(process)
    source.run(3)

    target_processes = make_processes()
    target = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    for process in target_processes:
        target.register(process)
    target.import_state(fixed_to_mesa_state(source.export_state()))
    target.run_before(7)

    for index in range(2):
        combined_trace = source_processes[index].trace + target_processes[index].trace
        assert combined_trace == reference_processes[index].trace
        assert target_processes[index].value == reference_processes[index].value == 7


def test_mesa_to_fixed_uninterrupted_and_switched_traces_match():
    reference_processes = make_processes()
    reference = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    for process in reference_processes:
        reference.register(process)
    reference.run_before(3)
    reference.run_before(7)

    source_processes = make_processes()
    source = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    for process in source_processes:
        source.register(process)
    source.run_before(3)

    target_processes = make_processes()
    target = FixedStepABM()
    for process in target_processes:
        target.register(process)
    target.import_state(mesa_to_fixed_state(source.export_state()))
    target.run(4)

    for index in range(2):
        combined_trace = source_processes[index].trace + target_processes[index].trace
        assert combined_trace == reference_processes[index].trace
        assert target_processes[index].value == reference_processes[index].value == 7


def test_fixed_to_mesa_preserves_stage_order_even_when_registration_order_differs():
    source_order = []
    source_processes = [
        DualStepProcess("late-stage", 10, source_order),
        DualStepProcess("early-stage", 0, source_order),
    ]
    source = FixedStepABM()
    for process in source_processes:
        source.register(process)
    source.run(1)

    target_order = []
    target_processes = [
        DualStepProcess("late-stage", 10, target_order),
        DualStepProcess("early-stage", 0, target_order),
    ]
    target = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    for process in target_processes:
        target.register(process)
    target.import_state(fixed_to_mesa_state(source.export_state()))
    target.run_before(2)

    assert source_order == [(0, "early-stage"), (0, "late-stage")]
    assert target_order == [(1, "early-stage"), (1, "late-stage")]


def test_mesa_to_fixed_rejects_non_unit_step_size():
    source = PortableHybridABM(step_size=2, callback_registry=CallbackRegistry())
    source.register(DualStepProcess("process", stage=0))
    source.run_before(2)

    with pytest.raises(ValueError, match="step_size=1"):
        mesa_to_fixed_state(source.export_state())


def test_mesa_to_fixed_rejects_pending_events():
    registry = CallbackRegistry()
    registry.register("noop", "noop-v1", lambda _payload: lambda *_args: None)
    source = PortableHybridABM(step_size=1, callback_registry=registry)
    source.register(DualStepProcess("process", stage=0))
    source.schedule_registered_at(5, "noop")
    source.run_before(1)

    with pytest.raises(ValueError, match="pending events"):
        mesa_to_fixed_state(source.export_state())


def test_mesa_to_fixed_rejects_event_history_even_after_event_is_cancelled():
    registry = CallbackRegistry()
    registry.register("noop", "noop-v1", lambda _payload: lambda *_args: None)
    source = PortableHybridABM(step_size=1, callback_registry=registry)
    source.register(DualStepProcess("process", stage=0))
    handle = source.schedule_registered_at(10, "noop")
    assert source.cancel(handle) is True
    source.run_before(1)

    with pytest.raises(ValueError, match="event scheduling history"):
        mesa_to_fixed_state(source.export_state())


def make_processes_from_stages(stages):
    return [
        DualStepProcess(f"process-{index}", stage)
        for index, stage in enumerate(stages)
    ]


@settings(max_examples=30, deadline=None)
@given(
    stages=st.lists(st.integers(min_value=-2, max_value=2), min_size=1, max_size=5),
    switch_tick=st.integers(min_value=0, max_value=5),
    final_tick=st.integers(min_value=1, max_value=8),
)
def test_fixed_to_mesa_property_trace_equivalence(stages, switch_tick, final_tick):
    assume(final_tick > switch_tick)
    reference_processes = make_processes_from_stages(stages)
    reference = FixedStepABM()
    for process in reference_processes:
        reference.register(process)
    reference.run(final_tick)

    source_processes = make_processes_from_stages(stages)
    source = FixedStepABM()
    for process in source_processes:
        source.register(process)
    source.run(switch_tick)

    target_processes = make_processes_from_stages(stages)
    target = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    for process in target_processes:
        target.register(process)
    target.import_state(fixed_to_mesa_state(source.export_state()))
    target.run_before(final_tick)

    for index in range(len(stages)):
        assert source_processes[index].trace + target_processes[index].trace == (
            reference_processes[index].trace
        )


@settings(max_examples=30, deadline=None)
@given(
    stages=st.lists(st.integers(min_value=-2, max_value=2), min_size=1, max_size=5),
    switch_tick=st.integers(min_value=0, max_value=5),
    final_tick=st.integers(min_value=1, max_value=8),
)
def test_mesa_to_fixed_property_trace_equivalence(stages, switch_tick, final_tick):
    assume(final_tick > switch_tick)
    reference_processes = make_processes_from_stages(stages)
    reference = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    for process in reference_processes:
        reference.register(process)
    reference.run_before(switch_tick)
    reference.run_before(final_tick)

    source_processes = make_processes_from_stages(stages)
    source = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    for process in source_processes:
        source.register(process)
    source.run_before(switch_tick)

    target_processes = make_processes_from_stages(stages)
    target = FixedStepABM()
    for process in target_processes:
        target.register(process)
    target.import_state(mesa_to_fixed_state(source.export_state()))
    target.run(final_tick - switch_tick)

    for index in range(len(stages)):
        assert source_processes[index].trace + target_processes[index].trace == (
            reference_processes[index].trace
        )
