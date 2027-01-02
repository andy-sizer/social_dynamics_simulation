"""Integration coverage for the deterministic seven-family stress scenario."""

import pytest


from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEventRunner,
)
from social_dynamics_simulation.experiments.mixed_hazard_stress_scenario import (
    build_mixed_hazard_plan,
)
from social_dynamics_simulation.experiments.terrain_environment_event_backend import (
    TerrainEnvironmentEventBackend,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer, World
from social_dynamics_simulation.ui.ui_runtime_control import RuntimeControlService


pytestmark = [pytest.mark.fast, pytest.mark.integration]


def make_world(rows=8, columns=8):
    return World(
        "mixed-hazard-test-world",
        GridSpec(
            rows=rows,
            columns=columns,
            cell_size_m=100.0,
            origin_x_m=0.0,
            origin_y_m=0.0,
            crs="EPSG:3857",
        ),
        RasterLayer(
            "elevation",
            "elevation",
            "m",
            tuple(tuple(10.0 for _ in range(columns)) for _ in range(rows)),
        ),
        (),
    )


def test_stress_plan_contains_all_seven_families_and_overlapping_events():
    plan = build_mixed_hazard_plan(
        horizon_exclusive=40,
        events_per_family=4,
        rows=8,
        columns=8,
    )

    assert plan.execution_mode == "concurrent"
    assert plan.horizon_exclusive == 40
    assert len(plan.events) == 7 * 4
    assert {event.event_type for event in plan.events} == {
        "storm_lifecycle",
        "river_flood_event",
        "tsunami_event",
        "storm_surge_event",
        "volcanic_eruption",
        "earthquake_event",
        "wildfire_event",
    }
    tick_zero_types = {event.event_type for event in plan.events if event.tick == 0}
    assert len(tick_zero_types) == 7
    assert [event.tick for event in plan.events] == sorted(
        event.tick for event in plan.events
    )


def test_all_seven_families_execute_together_and_survive_replay_capture():
    plan = build_mixed_hazard_plan(
        horizon_exclusive=40,
        events_per_family=4,
        rows=8,
        columns=8,
    )
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=40,
        world=make_world(),
    )

    result = EnvironmentalEventRunner().run(plan, backend)

    assert result.final_observation.run.tick == 40
    assert result.plan.fingerprint == plan.fingerprint
    event_records = [
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "event"
    ]
    assert len(event_records) == len(plan.events)
    assert {record.event_id for record in event_records} == {
        event.event_id for event in plan.events
    }
    assert {record.source_subsystem for record in event_records} >= {
        "storm_model",
        "environmental_hazard_handler",
    }
    assert {
        record.event_type.removesuffix("_recorded")
        for record in event_records
        if record.source_subsystem == "environmental_hazard_handler"
    } == {
        "river_flood_event",
        "tsunami_event",
        "storm_surge_event",
        "volcanic_eruption",
        "earthquake_event",
        "wildfire_event",
    }
    assert result.frames
    assert result.frames[-1].tick == result.final_observation.run.tick


def test_all_seven_families_are_accepted_by_live_runtime_control():
    plan = build_mixed_hazard_plan(
        horizon_exclusive=40,
        events_per_family=4,
        rows=8,
        columns=8,
    )
    service = RuntimeControlService()
    status, created = service.create_run(
        {
            "request_id": "mixed-seven-hazard-stress",
            "scenario_id": "valley_storm",
            "event_plan": [
                {
                    "event_id": event.event_id,
                    "event_type": event.event_type,
                    "tick": event.tick,
                    "payload": dict(event.payload),
                }
                for event in plan.events
            ],
        }
    )
    assert status == 201
    run_id = created["run_id"]
    _, started = service.command(
        run_id,
        {
            "request_id": "mixed-seven-hazard-start",
            "command": "start",
            "expected_tick": 0,
            "expected_revision": created["view"]["run"]["revision"],
        },
    )
    _, advanced = service.command(
        run_id,
        {
            "request_id": "mixed-seven-hazard-advance",
            "command": "advance_to_tick",
            "expected_tick": 0,
            "expected_revision": started["view"]["run"]["revision"],
            "target_tick": 40,
        },
    )
    recorded_ids = {
        record["observation"]["event_id"]
        for record in advanced["view"]["history"]["records"]
        if record["kind"] == "event"
    }
    assert recorded_ids == {event.event_id for event in plan.events}


def test_stress_plan_rejects_invalid_scale_inputs():
    with pytest.raises(ValueError, match="horizon_exclusive"):
        build_mixed_hazard_plan(horizon_exclusive=10_001)
    with pytest.raises(ValueError, match="events_per_family"):
        build_mixed_hazard_plan(events_per_family=1)
    with pytest.raises(ValueError, match="rows and columns"):
        build_mixed_hazard_plan(rows=3, columns=8)
