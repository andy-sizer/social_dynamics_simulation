"""Integration tests for generic event plans on the terrain runtime."""

# ruff: noqa: I001

import json

import pytest

from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
    EnvironmentalEventPlan,
    EnvironmentalEventRunner,
)
from social_dynamics_simulation.experiments.terrain_environment_event_backend import (
    EnvironmentalEventHandlerRegistry,
    StormLifecycleEventHandler,
    TerrainEnvironmentEventBackend,
)


def storm_event(event_id, tick, action, intensity_multiplier=None):
    payload = {"action": action}
    if intensity_multiplier is not None:
        payload["intensity_multiplier"] = intensity_multiplier
    return EnvironmentalEvent.create(event_id, "storm_lifecycle", tick, payload)


def test_event_runner_executes_storm_only_through_existing_runtime():
    plan = EnvironmentalEventPlan(
        (
            storm_event("start", 0, "start"),
            storm_event("intensify", 2, "intensity_change", 1.75),
            storm_event("end", 5, "end"),
        ),
        7,
        "single",
    )

    result = EnvironmentalEventRunner().run(
        plan, TerrainEnvironmentEventBackend(scenario_id="valley_storm")
    )

    assert [frame.tick for frame in result.frames] == [1, 3, 6]
    assert result.final_observation.run.tick == 7
    assert result.final_observation.run.state == "running"
    events = [
        record
        for record in result.final_observation.history.records
        if record.kind == "event"
    ]
    assert [record.observation.event_type for record in events] == [
        "storm_started",
        "storm_intensity_changed",
        "storm_ended",
    ]


def test_event_runner_executes_storm_with_coupled_river_floodplain_process():
    plan = EnvironmentalEventPlan(
        (
            storm_event("start", 0, "start"),
            storm_event("end", 12, "end"),
        ),
        13,
        "sequential",
    )

    result = EnvironmentalEventRunner().run(
        plan, TerrainEnvironmentEventBackend(scenario_id="river_floodplain")
    )

    assert result.final_observation.run.tick == 13
    processes = [
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "process"
    ]
    assert any(
        item.process_name == "rainfall_river_floodplain_coupling" for item in processes
    )
    river = next(
        item
        for item in processes
        if item.process_name == "rainfall_river_floodplain_coupling"
    )
    assert json.loads(river.diagnostics_json)["river_balance_error_m3"] == 0.0


def test_backend_rejects_event_type_without_a_physical_adapter():
    backend = TerrainEnvironmentEventBackend()
    event = EnvironmentalEvent.create("rain", "rainfall", 0, {"amount_mm": 10})
    with pytest.raises(ValueError, match="no terrain/environment handler"):
        backend.schedule(event)


def test_backend_rejects_invalid_storm_payload_before_runtime_creation():
    backend = TerrainEnvironmentEventBackend()
    event = EnvironmentalEvent.create(
        "bad", "storm_lifecycle", 0, {"action": "start", "intensity_multiplier": 2}
    )
    with pytest.raises(ValueError, match="payload fields"):
        backend.schedule(event)


def test_handler_registry_rejects_duplicate_and_unknown_event_types():
    registry = EnvironmentalEventHandlerRegistry((StormLifecycleEventHandler(),))
    with pytest.raises(ValueError, match="already registered"):
        registry.register(StormLifecycleEventHandler())
    with pytest.raises(ValueError, match="no terrain/environment handler"):
        registry.resolve("flood")


def test_same_tick_storm_handlers_keep_explicit_plan_order():
    plan = EnvironmentalEventPlan(
        (
            storm_event("z-start", 0, "start"),
            storm_event("a-intensity", 0, "intensity_change", 2.0),
            storm_event("end", 2, "end"),
        ),
        4,
        "single",
    )

    result = EnvironmentalEventRunner().run(
        plan, TerrainEnvironmentEventBackend(scenario_id="valley_storm")
    )

    events = [
        record.observation.event_type
        for record in result.final_observation.history.records
        if record.kind == "event"
    ]
    assert events == [
        "storm_started",
        "storm_intensity_changed",
        "storm_ended",
    ]


def test_backend_returns_complete_paginated_history_for_long_runs():
    plan = EnvironmentalEventPlan(
        (
            storm_event("start", 0, "start"),
            storm_event("end", 505, "end"),
        ),
        506,
        "single",
    )

    result = EnvironmentalEventRunner().run(
        plan, TerrainEnvironmentEventBackend(scenario_id="valley_storm")
    )

    assert result.final_observation.history.snapshot_count > 500
    assert len(result.final_observation.history.records) == (
        result.final_observation.history.snapshot_count
    )
    assert result.final_observation.history.has_more is False
    assert result.final_observation.history.next_cursor is None
