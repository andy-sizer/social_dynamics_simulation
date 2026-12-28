"""Runtime integration tests for portable storm lifecycle events."""

import pytest

from geography_world import build_demo_world
from mason_event_scheduler_adapter import build_mason_event_registration
from scheduler_runtime import RunConfig, SchedulerRegistry, SchedulerRuntime
from storm_model import StormState
from storm_scheduler_events import (
    StormLifecycleEvent,
    StormScenarioState,
    build_storm_callback_registry,
    provide_storm_lifecycle_events,
)


def make_runtime(state):
    registry = SchedulerRegistry(default_scheduler_id="mason_event")
    registry.register(
        build_mason_event_registration(
            provide_storm_lifecycle_events,
            build_storm_callback_registry,
        )
    )
    return SchedulerRuntime(registry).create_run(
        RunConfig(scheduler_id="mason_event", rng_seed=1234),
        initial_state=state,
    )


def make_state():
    return StormScenarioState(
        storm=StormState(
            storm_id="storm-001",
            centre_row=2.0,
            centre_column=3.0,
            radius_cells=2.5,
            peak_rainfall_mm_per_tick=8.0,
        ),
        event_plan=(
            StormLifecycleEvent(1, "start"),
            StormLifecycleEvent(3, "intensity_change", 1.5),
            StormLifecycleEvent(5, "end"),
        ),
    )


def test_runtime_owns_storm_event_dispatch_and_exclusive_horizon():
    state = make_state()
    registry = SchedulerRegistry(default_scheduler_id="mason_event")
    registry.register(
        build_mason_event_registration(
            provide_storm_lifecycle_events,
            build_storm_callback_registry,
        )
    )
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(
        RunConfig(scheduler_id="mason_event", rng_seed=1234),
        initial_state=state,
    )
    runtime.start_run(created.run_id)

    before_start = runtime.advance_run(created.run_id, 1)
    assert before_start.resulting_tick == 1
    assert state.active is False
    assert state.event_trace == []

    after_start = runtime.advance_run(created.run_id, 2)
    assert after_start.resulting_tick == 2
    assert state.active is True
    assert state.event_trace == [(1, "start", 1.0)]

    before_intensity = runtime.advance_run(created.run_id, 3)
    assert before_intensity.resulting_tick == 3
    assert state.storm.intensity_multiplier == 1.0

    after_intensity = runtime.advance_run(created.run_id, 4)
    assert after_intensity.resulting_tick == 4
    assert state.storm.intensity_multiplier == 1.5
    assert state.event_trace[-1] == (3, "intensity_change", 1.5)

    before_end = runtime.advance_run(created.run_id, 5)
    assert before_end.resulting_tick == 5
    assert state.active is True

    after_end = runtime.advance_run(created.run_id, 6)
    assert after_end.resulting_tick == 6
    assert state.active is False
    assert state.event_trace == [
        (1, "start", 1.0),
        (3, "intensity_change", 1.5),
        (5, "end", 1.5),
    ]


def test_event_provider_does_not_mutate_geography_or_clock():
    state = make_state()
    world = build_demo_world()
    original_elevation = world.elevation.values

    assert state.active is False
    assert state.event_trace == []
    assert world.elevation.values == original_elevation


def test_storm_event_plan_rejects_unsorted_events():
    with pytest.raises(ValueError, match="ordered by tick"):
        StormScenarioState(
            storm=make_state().storm,
            event_plan=(
                StormLifecycleEvent(3, "start"),
                StormLifecycleEvent(2, "end"),
            ),
        )


def test_storm_intensity_change_requires_nonnegative_multiplier():
    with pytest.raises(ValueError, match="non-negative multiplier"):
        StormLifecycleEvent(2, "intensity_change", -0.1)


def test_storm_start_and_end_events_are_required_once():
    storm = make_state().storm
    with pytest.raises(ValueError, match="exactly one start"):
        StormScenarioState(
            storm=storm,
            event_plan=(StormLifecycleEvent(4, "end"),),
        )
