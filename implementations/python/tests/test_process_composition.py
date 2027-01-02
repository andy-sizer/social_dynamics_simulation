"""Tests for deterministic recurring-process composition and activation windows."""

from dataclasses import dataclass

import pytest

from social_dynamics_simulation.core.process_composition import (
    ProcessComponentSpec,
    ProcessCompositionPlan,
    WindowedRecurringProcess,
)


@dataclass(frozen=True)
class Context:
    tick: int


class RecordingProcess:
    name = "recorder"
    stage = 20
    process_protocol_version = "test-v1"

    def __init__(self):
        self.ticks = []

    def step(self, context):
        self.ticks.append(context.tick)

    def export_state(self):
        return {"ticks": list(self.ticks)}

    def import_state(self, state):
        if not isinstance(state, dict) or set(state) != {"ticks"}:
            raise ValueError("invalid delegate state")
        self.ticks = list(state["ticks"])


def spec(
    component_id,
    stage=20,
    dependencies=(),
    active_from_tick=0,
    active_until_tick=None,
    version="1",
):
    return ProcessComponentSpec(
        component_id,
        version,
        stage,
        dependencies,
        active_from_tick,
        active_until_tick,
    )


def test_process_plan_uses_dependencies_then_stable_stage_and_id_order():
    plan = ProcessCompositionPlan(
        (
            spec("later", stage=5, dependencies=("base",)),
            spec("z-independent", stage=10),
            spec("base", stage=30),
            spec("a-independent", stage=10),
        )
    )
    assert [item.component_id for item in plan.ordered_components()] == [
        "a-independent",
        "z-independent",
        "base",
        "later",
    ]


def test_process_plan_rejects_missing_dependencies_and_cycles():
    with pytest.raises(ValueError, match="not registered"):
        ProcessCompositionPlan((spec("dependent", dependencies=("missing",)),))
    with pytest.raises(ValueError, match="cycle"):
        ProcessCompositionPlan(
            (
                spec("alpha", dependencies=("beta",)),
                spec("beta", dependencies=("alpha",)),
            )
        )


def test_process_plan_validates_component_identity_and_activation_window():
    with pytest.raises(ValueError, match="non-empty"):
        ProcessComponentSpec("", "1", 1)
    with pytest.raises(ValueError, match="version"):
        ProcessComponentSpec("process", "", 1)
    with pytest.raises(ValueError, match="stage"):
        ProcessComponentSpec("process", "1", -1)
    with pytest.raises(TypeError, match="dependencies"):
        ProcessComponentSpec("process", "1", 1, dependencies=["other"])
    with pytest.raises(ValueError, match="unique"):
        ProcessComponentSpec("process", "1", 1, dependencies=("other", "other"))
    with pytest.raises(ValueError, match="itself"):
        ProcessComponentSpec("process", "1", 1, dependencies=("process",))
    with pytest.raises(ValueError, match="active_from_tick"):
        ProcessComponentSpec("process", "1", 1, active_from_tick=-1)
    with pytest.raises(ValueError, match="active_until_tick"):
        ProcessComponentSpec("process", "1", 1, active_from_tick=3, active_until_tick=3)


def test_active_processes_require_active_dependencies():
    plan = ProcessCompositionPlan(
        (
            spec("base", active_from_tick=0, active_until_tick=5),
            spec("dependent", dependencies=("base",), active_from_tick=2),
        )
    )
    assert [item.component_id for item in plan.active_at(1)] == ["base"]
    assert [item.component_id for item in plan.active_at(3)] == [
        "base",
        "dependent",
    ]
    with pytest.raises(ValueError, match="inactive dependency"):
        plan.active_at(5)
    with pytest.raises(ValueError, match="non-negative"):
        plan.active_at(-1)


def test_process_plan_fingerprint_is_order_independent_and_version_sensitive():
    first = ProcessCompositionPlan(
        (spec("a"), spec("c"), spec("b", dependencies=("a", "c")))
    )
    reordered = ProcessCompositionPlan(
        (spec("b", dependencies=("c", "a")), spec("c"), spec("a"))
    )
    revised = ProcessCompositionPlan(
        (spec("a", version="2"), spec("c"), spec("b", dependencies=("a", "c")))
    )
    assert first.fingerprint == reordered.fingerprint
    assert first.fingerprint != revised.fingerprint
    assert len(first.fingerprint) == 64


def test_windowed_process_runs_only_inside_its_half_open_activation_window():
    delegate = RecordingProcess()
    wrapped = WindowedRecurringProcess(
        delegate, spec("recorder", active_from_tick=2, active_until_tick=4)
    )
    for tick in range(6):
        wrapped.step(Context(tick))
    assert delegate.ticks == [2, 3]


def test_windowed_process_checkpoint_round_trip_and_plan_validation():
    delegate = RecordingProcess()
    wrapped = WindowedRecurringProcess(
        delegate, spec("recorder", active_from_tick=1, active_until_tick=4)
    )
    wrapped.step(Context(1))
    state = wrapped.export_state()
    restored_delegate = RecordingProcess()
    restored = WindowedRecurringProcess(
        restored_delegate, spec("recorder", active_from_tick=1, active_until_tick=4)
    )
    restored.import_state(state)
    restored.step(Context(2))
    assert restored_delegate.ticks == [1, 2]
    with pytest.raises(ValueError, match="does not match"):
        restored.import_state(
            {
                **state,
                "component_version": "2",
            }
        )
    with pytest.raises(ValueError, match="does not match"):
        restored.import_state(
            {
                **state,
                "plan_fingerprint": "a" * 64,
            }
        )
    with pytest.raises(ValueError, match="fields"):
        restored.import_state({"schema_version": "wrong"})


def test_windowed_process_rejects_invalid_context_and_delegate():
    with pytest.raises(TypeError, match="stateful recurring"):
        WindowedRecurringProcess(object(), spec("recorder"))
    wrapped = WindowedRecurringProcess(RecordingProcess(), spec("recorder"))
    with pytest.raises(ValueError, match="non-negative tick"):
        wrapped.step(Context(-1))


def test_windowed_process_rejects_inactive_dependency_at_activation_time():
    dependency = spec("base", active_from_tick=0, active_until_tick=2)
    dependent = spec(
        "dependent",
        dependencies=("base",),
        active_from_tick=0,
        active_until_tick=4,
    )
    wrapped = WindowedRecurringProcess(
        RecordingProcess(),
        dependent,
        dependency_specs=(dependency,),
        plan_fingerprint="a" * 64,
    )
    with pytest.raises(RuntimeError, match="inactive dependencies"):
        wrapped.step(Context(2))
