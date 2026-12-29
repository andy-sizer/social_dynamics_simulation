"""Canonical process context and compatibility alias tests."""

import pytest

from fixed_step_abm import StepContext as FixedStepContext
from portable_scheduler_contracts import SchedulerNeutralProcessContext as LegacyContext
from social_dynamics_simulation.core.process_contracts import (
    SchedulerNeutralProcessContext,
    SchedulerNeutralRecurringProcess,
)


def test_legacy_scheduler_contract_reexports_canonical_context():
    assert LegacyContext is SchedulerNeutralProcessContext
    assert FixedStepContext is SchedulerNeutralProcessContext


def test_context_uses_integer_tick_and_step_index():
    context = SchedulerNeutralProcessContext(tick=4, step_index=7)

    assert context.tick == 4
    assert context.step_index == 7
    assert context.time == 4


def test_context_preserves_legacy_time_keyword():
    context = SchedulerNeutralProcessContext(time=3, step_index=2)

    assert context.tick == 3
    assert context.time == 3


def test_context_rejects_conflicting_tick_and_time():
    with pytest.raises(ValueError, match="must agree"):
        SchedulerNeutralProcessContext(tick=3, time=4)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"tick": -1},
        {"tick": True},
        {"tick": 1.5},
        {"step_index": -1},
        {"step_index": True},
    ],
)
def test_context_rejects_invalid_integer_values(kwargs):
    with pytest.raises(ValueError):
        SchedulerNeutralProcessContext(**kwargs)


def test_recurring_process_protocol_is_available_from_core():
    assert SchedulerNeutralRecurringProcess.__module__ == (
        "social_dynamics_simulation.core.process_contracts"
    )
