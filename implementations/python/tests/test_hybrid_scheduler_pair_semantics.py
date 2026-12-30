"""Executable semantic probes for Mesa/engine hybrid scheduler equivalence.

These tests intentionally document both an aligned no-event equivalence case
and counterexamples to unrestricted equivalence. They do not enable switching.
"""

import pytest

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.engines.engine_hybrid import (
    AdvanceContext,
    EngineHybrid,
)
from social_dynamics_simulation.scheduling.engines.hybrid_abm import (
    HybridABM,
    HybridContext,
)
from social_dynamics_simulation.scheduling.engines.portable_engine_hybrid import (
    PortableEngineHybrid,
)
from social_dynamics_simulation.scheduling.engines.portable_hybrid_abm import (
    PortableHybridABM,
)


class DualProtocolProcess:
    """A deliberately dual-protocol process with explicit interval semantics."""

    state_schema_version = "dual-protocol-state-v1"

    def __init__(self, name: str = "population", stage: int = 0, step_size: int = 4):
        self.name = name
        self.stage = stage
        self.step_size = step_size
        self.value = 0
        self.activations = []

    def step(self, context: HybridContext) -> None:
        self.value += self.step_size
        self.activations.append(("step", context.time, context.step_index, self.value))

    def advance(self, context: AdvanceContext) -> None:
        self.value += context.delta
        self.activations.append(
            ("advance", context.start_time, context.end_time, self.value)
        )

    def export_state(self):
        return {"value": self.value}

    def import_state(self, state):
        self.value = state["value"]


def mesa_to_engine_state(source_state, *, enforce_alignment=True):
    """Test-only translator for an event-free dual-protocol process."""
    step_size = source_state["step_size"]
    now = source_state["now"]
    if enforce_alignment and now % step_size:
        raise ValueError("restricted translation requires an aligned safe point")
    if source_state["events"]:
        raise ValueError("restricted translation does not support pending events")
    if len(source_state["processes"]) != 1:
        raise ValueError("fixture translator expects exactly one process")
    process = source_state["processes"][0]
    if enforce_alignment and process["next_activation"]["time"] != now:
        raise ValueError("source activation is not aligned to the switch tick")
    return {
        "schema_version": PortableEngineHybrid.STATE_SCHEMA_VERSION,
        "now": now,
        "integration_step": step_size,
        "next_integration_time": (now // step_size + 1) * step_size,
        "started": source_state["started"],
        "next_event_id": source_state["next_event_id"],
        "next_sequence": source_state["next_sequence"],
        "processes": [
            {
                "process_id": process["process_id"],
                "name": process["name"],
                "registration_order": process["registration_order"],
                "state_schema_version": process["state_schema_version"],
                "state": process["state"],
            }
        ],
        "events": [],
    }


def run_mesa_to_engine_continuation(switch_tick, horizon):
    source_process = DualProtocolProcess()
    source = PortableHybridABM(step_size=4, callback_registry=CallbackRegistry())
    source.register(source_process)
    source.run_before(switch_tick)
    target_process = DualProtocolProcess()
    target = PortableEngineHybrid(
        integration_step=4, callback_registry=CallbackRegistry()
    )
    target.register(target_process)
    target.import_state(
        mesa_to_engine_state(source.export_state(), enforce_alignment=False)
    )
    target.run_before(horizon)
    return target_process.value


def test_dual_protocol_process_matches_at_aligned_safe_points_without_events():
    mesa = HybridABM(step_size=4)
    engine = EngineHybrid(integration_step=4)
    mesa_process = DualProtocolProcess()
    engine_process = DualProtocolProcess()
    mesa.register(mesa_process)
    engine.register(engine_process)

    mesa.run_before(8)
    engine.run_before(8)

    assert mesa.now == engine.now == 8
    assert mesa_process.value == engine_process.value == 8


def test_uninterrupted_and_switched_traces_match_only_for_aligned_event_free_case():
    reference_process = DualProtocolProcess()
    reference = HybridABM(step_size=4)
    reference.register(reference_process)
    reference.run_before(4)
    reference.run_before(8)

    switched_value = run_mesa_to_engine_continuation(4, 8)

    assert reference_process.value == switched_value == 8


def test_restricted_translator_rejects_non_aligned_switch_tick():
    source = PortableHybridABM(step_size=4, callback_registry=CallbackRegistry())
    source.register(DualProtocolProcess())
    source.run_before(2)

    with pytest.raises(ValueError, match="aligned safe point"):
        mesa_to_engine_state(source.export_state())


def test_uninterrupted_and_switched_traces_diverge_at_non_aligned_switch_tick():
    reference_process = DualProtocolProcess()
    reference = HybridABM(step_size=4)
    reference.register(reference_process)
    reference.run_before(2)
    reference.run_before(4)

    switched_value = run_mesa_to_engine_continuation(2, 4)

    assert reference_process.value == 4
    assert switched_value == 6


def test_non_aligned_safe_point_diverges_for_point_activation_vs_interval_advance():
    mesa = HybridABM(step_size=4)
    engine = EngineHybrid(integration_step=4)
    mesa_process = DualProtocolProcess()
    engine_process = DualProtocolProcess()
    mesa.register(mesa_process)
    engine.register(engine_process)

    mesa.run_before(5)
    engine.run_before(5)

    assert mesa.now == engine.now == 5
    assert mesa_process.value == 8
    assert engine_process.value == 5


def test_event_inside_integration_interval_observes_different_process_state():
    mesa = HybridABM(step_size=4)
    engine = EngineHybrid(integration_step=4)
    mesa_process = DualProtocolProcess()
    engine_process = DualProtocolProcess()
    mesa_observations = []
    engine_observations = []
    mesa.register(mesa_process)
    engine.register(engine_process)
    mesa.schedule_at(
        2, lambda _handle, time: mesa_observations.append((time, mesa_process.value))
    )
    engine.schedule_at(
        2,
        lambda _handle, time: engine_observations.append((time, engine_process.value)),
    )

    mesa.run_before(4)
    engine.run_before(4)

    assert mesa_observations == [(2, 4)]
    assert engine_observations == [(2, 2)]
    assert mesa_process.value == engine_process.value == 4


def test_event_at_integration_boundary_has_different_process_visibility():
    mesa = HybridABM(step_size=4)
    engine = EngineHybrid(integration_step=4)
    mesa_process = DualProtocolProcess(stage=-10)
    engine_process = DualProtocolProcess(stage=-10)
    mesa_observations = []
    engine_observations = []
    mesa.register(mesa_process)
    engine.register(engine_process)
    mesa.schedule_at(
        4, lambda _handle, time: mesa_observations.append((time, mesa_process.value))
    )
    engine.schedule_at(
        4,
        lambda _handle, time: engine_observations.append((time, engine_process.value)),
    )

    mesa.run_before(5)
    engine.run_before(5)

    assert mesa_observations == [(4, 8)]
    assert engine_observations == [(4, 4)]


def test_same_time_process_order_uses_stage_in_mesa_but_registration_in_engine():
    mesa = HybridABM(step_size=4)
    engine = EngineHybrid(integration_step=4)
    mesa_order = []
    engine_order = []
    mesa.register(DualProtocolProcess("first-registered", stage=10))
    mesa.register(DualProtocolProcess("second-registered", stage=0))
    engine.register(DualProtocolProcess("first-registered", stage=10))
    engine.register(DualProtocolProcess("second-registered", stage=0))

    # Replace activation methods with trace-only wrappers while preserving each
    # scheduler's actual process ordering rules.
    mesa._processes = [
        (stage, process_id, TraceProcess(process.name, stage, mesa_order))
        for stage, process_id, process in mesa._processes
    ]
    engine._processes = [
        (order, TraceProcess(process.name, process.name, engine_order))
        for order, process in engine._processes
    ]

    mesa.run_before(1)
    engine.run_before(1)

    assert mesa_order == ["second-registered", "first-registered"]
    assert engine_order == ["first-registered", "second-registered"]


class TraceProcess:
    def __init__(self, name, stage, trace):
        self.name = name
        self.stage = stage
        self.trace = trace

    def step(self, _context):
        self.trace.append(self.name)

    def advance(self, _context):
        self.trace.append(self.name)
