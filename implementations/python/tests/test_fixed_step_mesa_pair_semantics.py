"""Restricted semantic probes for fixed-step and Mesa hybrid continuation."""

import pytest
from hypothesis import assume, given, settings
from hypothesis import strategies as st

from social_dynamics_simulation.core.process_contracts import (
    RECURRING_PROCESS_PROTOCOL_VERSION,
    SchedulerNeutralProcessContext,
)
from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.engines.fixed_step_abm import (
    FixedStepABM,
    StepContext,
)
from social_dynamics_simulation.scheduling.engines.hybrid_abm import HybridContext
from social_dynamics_simulation.scheduling.engines.portable_hybrid_abm import (
    PortableHybridABM,
)
from social_dynamics_simulation.scheduling.translators import (
    fixed_step_to_mesa_hybrid,
    mesa_hybrid_to_fixed_step,
)


class DualStepProcess:
    """A process accepting both scheduler context types with identical semantics."""

    state_schema_version = "dual-step-process-v1"
    process_protocol_version = RECURRING_PROCESS_PROTOCOL_VERSION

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
    target.import_state(fixed_step_to_mesa_hybrid(source.export_state()))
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
    target.import_state(mesa_hybrid_to_fixed_step(source.export_state()))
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
    target.import_state(fixed_step_to_mesa_hybrid(source.export_state()))
    target.run_before(2)

    assert source_order == [(0, "early-stage"), (0, "late-stage")]
    assert target_order == [(1, "early-stage"), (1, "late-stage")]


def test_mesa_to_fixed_rejects_non_unit_step_size():
    source = PortableHybridABM(step_size=2, callback_registry=CallbackRegistry())
    source.register(DualStepProcess("process", stage=0))
    source.run_before(2)

    with pytest.raises(ValueError, match="step_size=1"):
        mesa_hybrid_to_fixed_step(source.export_state())


def test_mesa_to_fixed_rejects_pending_events():
    registry = CallbackRegistry()
    registry.register("noop", "noop-v1", lambda _payload: lambda *_args: None)
    source = PortableHybridABM(step_size=1, callback_registry=registry)
    source.register(DualStepProcess("process", stage=0))
    source.schedule_registered_at(5, "noop")
    source.run_before(1)

    with pytest.raises(ValueError, match="pending events"):
        mesa_hybrid_to_fixed_step(source.export_state())


def test_mesa_to_fixed_rejects_event_history_even_after_event_is_cancelled():
    registry = CallbackRegistry()
    registry.register("noop", "noop-v1", lambda _payload: lambda *_args: None)
    source = PortableHybridABM(step_size=1, callback_registry=registry)
    source.register(DualStepProcess("process", stage=0))
    handle = source.schedule_registered_at(10, "noop")
    assert source.cancel(handle) is True
    source.run_before(1)

    with pytest.raises(ValueError, match="event scheduling history"):
        mesa_hybrid_to_fixed_step(source.export_state())


def make_processes_from_stages(stages):
    return [
        DualStepProcess(f"process-{index}", stage) for index, stage in enumerate(stages)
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
    target.import_state(fixed_step_to_mesa_hybrid(source.export_state()))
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
    target.import_state(mesa_hybrid_to_fixed_step(source.export_state()))
    target.run(final_tick - switch_tick)

    for index in range(len(stages)):
        assert source_processes[index].trace + target_processes[index].trace == (
            reference_processes[index].trace
        )


def test_fixed_to_mesa_rejects_non_string_nested_process_state_keys():
    source = FixedStepABM()
    source.register(make_processes()[0])
    source.run(1)
    state = source.export_state()
    state["processes"][0]["state"] = {"nested": {1: "not-portable"}}

    with pytest.raises(ValueError, match="non-string object key"):
        fixed_step_to_mesa_hybrid(state)


def test_mesa_to_fixed_rejects_noncanonical_activation_sequence():
    source = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    for process in make_processes():
        source.register(process)
    source.run_before(2)
    state = source.export_state()
    state["processes"][0]["next_activation"]["sequence"] += 1

    with pytest.raises(ValueError, match="sequence is not canonical"):
        mesa_hybrid_to_fixed_step(state)


def test_fixed_step_and_mesa_supply_the_same_scheduler_neutral_context_type():
    contexts = []

    class ContextProbe(DualStepProcess):
        def step(self, context):
            contexts.append(context)

    fixed = FixedStepABM()
    fixed.register(ContextProbe("fixed", 0))
    fixed.run(1)

    mesa = PortableHybridABM(step_size=1, callback_registry=CallbackRegistry())
    mesa.register(ContextProbe("mesa", 0))
    mesa.run_before(1)

    assert StepContext is HybridContext is SchedulerNeutralProcessContext
    assert [type(item) for item in contexts] == [
        SchedulerNeutralProcessContext,
        SchedulerNeutralProcessContext,
    ]
    assert [(item.tick, item.time, item.step_index) for item in contexts] == [
        (0, 0, 0),
        (0, 0, 0),
    ]


def test_fixed_to_mesa_rejects_process_without_shared_protocol_version():
    class LegacyProcess(DualStepProcess):
        process_protocol_version = None

    source = FixedStepABM()
    source.register(LegacyProcess("legacy", 0))
    source.run(1)

    with pytest.raises(ValueError, match="scheduler-neutral recurring protocol"):
        fixed_step_to_mesa_hybrid(source.export_state())


def test_fixed_step_and_mesa_state_round_trip_versioned_process_contract():
    fixed = FixedStepABM()
    fixed.register(DualStepProcess("portable", 0))
    fixed.run(2)
    state = fixed.export_state()

    assert state["schema_version"] == "fixed-step-state-v2"
    assert state["processes"][0]["process_protocol_version"] == (
        RECURRING_PROCESS_PROTOCOL_VERSION
    )

    mesa_state = fixed_step_to_mesa_hybrid(state)
    assert mesa_state["schema_version"] == PortableHybridABM.STATE_SCHEMA_VERSION
    assert mesa_state["processes"][0]["process_protocol_version"] == (
        RECURRING_PROCESS_PROTOCOL_VERSION
    )


def test_shared_process_context_retains_legacy_mesa_time_keyword():
    context = HybridContext(time=4, step_index=3)
    assert context.tick == 4
    assert context.time == 4
    assert context.step_index == 3
