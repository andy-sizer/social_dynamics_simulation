"""Integration tests for generic event plans on the terrain runtime."""

# ruff: noqa: I001

import json

import pytest


from social_dynamics_simulation.application.terrain_environment_simulation import (
    TerrainEnvironmentSimulation,
)
from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
    EnvironmentalEventPlan,
    EnvironmentalEventRunner,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer, World
from social_dynamics_simulation.experiments.terrain_environment_event_backend import (
    DroughtLifecycleEventHandler,
    EnvironmentalEventHandlerRegistry,
    RainfallPulseEventHandler,
    SpatialRainfallPulseEventHandler,
    StormLifecycleEventHandler,
    StormTrackUpdateEventHandler,
    TerrainEnvironmentEventBackend,
)


pytestmark = [pytest.mark.fast, pytest.mark.integration]


def storm_event(
    event_id, tick, action, intensity_multiplier=None, storm_id="demo-storm"
):
    payload = {"action": action}
    if intensity_multiplier is not None:
        payload["intensity_multiplier"] = intensity_multiplier
    if storm_id != "demo-storm":
        payload["storm_id"] = storm_id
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
    assert [record.observation.event_id for record in events] == [
        "start",
        "intensify",
        "end",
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


def test_environmental_event_rejects_non_finite_rainfall_payload():
    with pytest.raises(ValueError, match="portable JSON"):
        EnvironmentalEvent.create(
            "rain", "rainfall_pulse", 0, {"rainfall_mm": float("inf")}
        )


@pytest.mark.parametrize("amount", [-1, True, "heavy", 10**1000])
def test_rainfall_handler_rejects_invalid_pulse_amount(amount):
    handler = RainfallPulseEventHandler()
    pulse = EnvironmentalEvent.create(
        "rain", "rainfall_pulse", 0, {"rainfall_mm": amount}
    )
    with pytest.raises(ValueError, match="finite and non-negative"):
        handler.translate(pulse)


def test_rainfall_only_run_is_executed_and_recorded():
    plan = EnvironmentalEventPlan(
        (
            EnvironmentalEvent.create(
                "rain-a", "rainfall_pulse", 0, {"rainfall_mm": 5.0}
            ),
            EnvironmentalEvent.create(
                "rain-b", "rainfall_pulse", 2, {"rainfall_mm": 3.0}
            ),
        ),
        4,
        "single",
    )
    result = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(horizon_exclusive=4),
    )

    assert result.final_observation.run.tick == 4
    events = [
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "event"
    ]
    rainfall_events = [
        item for item in events if item.event_type == "rainfall_pulse_applied"
    ]
    assert [item.event_id for item in rainfall_events] == ["rain-a", "rain-b"]
    assert [json.loads(item.data_json) for item in rainfall_events] == [
        {"event_tick": 0, "rainfall_mm": 5.0},
        {"event_tick": 2, "rainfall_mm": 3.0},
    ]
    first_rain_index = next(
        index
        for index, record in enumerate(result.final_observation.history.records)
        if record.kind == "event" and record.observation.event_id == "rain-a"
    )
    first_process_index = next(
        index
        for index, record in enumerate(result.final_observation.history.records)
        if record.kind == "process"
        and record.observation.tick == 0
        and record.observation.process_name == "environmental_water_step"
    )
    assert first_rain_index < first_process_index


def test_concurrent_storm_and_rainfall_pulse_are_additive():
    plan = EnvironmentalEventPlan(
        (
            storm_event("storm-start", 0, "start"),
            EnvironmentalEvent.create(
                "rain", "rainfall_pulse", 0, {"rainfall_mm": 4.0}
            ),
            storm_event("storm-end", 3, "end"),
        ),
        4,
        "concurrent",
    )
    result = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(horizon_exclusive=4),
    )

    process = next(
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "process"
        and record.observation.process_name == "environmental_water_step"
    )
    diagnostics = json.loads(process.diagnostics_json)
    assert diagnostics["rainfall_input_mm"] > 4.0
    event_types = {
        record.observation.event_type
        for record in result.final_observation.history.records
        if record.kind == "event"
    }
    assert {
        "storm_started",
        "storm_ended",
        "rainfall_pulse_applied",
    } <= event_types


def test_rainfall_pulse_can_run_through_river_floodplain_process():
    plan = EnvironmentalEventPlan(
        (
            EnvironmentalEvent.create(
                "catchment-rain",
                "rainfall_pulse",
                0,
                {"rainfall_mm": 12.0},
            ),
        ),
        2,
        "single",
    )
    result = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(
            horizon_exclusive=2,
            scenario_id="river_floodplain",
        ),
    )

    river = next(
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "process"
        and record.observation.process_name == "rainfall_river_floodplain_coupling"
    )
    assert json.loads(river.diagnostics_json)["river_balance_error_m3"] == 0.0


def test_rainfall_event_handler_continues_after_checkpoint_restore():
    original = TerrainEnvironmentSimulation()
    events = (
        storm_event("storm-start-checkpoint", 0, "start"),
        EnvironmentalEvent.create(
            "rain-before-checkpoint",
            "rainfall_pulse",
            0,
            {"rainfall_mm": 4.0},
        ),
        EnvironmentalEvent.create(
            "rain-after-checkpoint",
            "rainfall_pulse",
            2,
            {"rainfall_mm": 6.0},
        ),
        storm_event("storm-end-checkpoint", 3, "end"),
    )
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=4,
        simulation=original,
    )
    for item in events:
        backend.schedule(item)
    backend.start()
    backend.advance_to(1)
    checkpoint = original.checkpoint_run(backend.run_id)

    restored = TerrainEnvironmentSimulation()
    snapshot = restored.restore_checkpoint(checkpoint)
    resumed_backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=4,
        simulation=restored,
    )
    resumed_backend.attach_restored_run(snapshot.run_id, events)
    restored.resume_run(snapshot.run_id)
    resumed_backend.advance_to(4)
    observation = resumed_backend.observe()

    rainfall_ids = [
        record.observation.event_id
        for record in observation.history.records
        if record.kind == "event"
        and record.observation.event_type == "rainfall_pulse_applied"
    ]
    assert rainfall_ids == [
        "rain-before-checkpoint",
        "rain-after-checkpoint",
    ]
    storm_ids = [
        record.observation.event_id
        for record in observation.history.records
        if record.kind == "event"
        and record.observation.event_type in {"storm_started", "storm_ended"}
    ]
    assert storm_ids == ["storm-start-checkpoint", "storm-end-checkpoint"]
    assert observation.run.tick == 4


def test_river_floodplain_backend_rejects_horizon_beyond_configured_forcing():
    with pytest.raises(ValueError, match="at most 500 ticks"):
        TerrainEnvironmentEventBackend(
            horizon_exclusive=501,
            scenario_id="river_floodplain",
        )


def test_event_plan_fingerprint_is_stable_and_changes_with_plan_content():
    first = TerrainEnvironmentEventBackend(horizon_exclusive=4)
    second = TerrainEnvironmentEventBackend(horizon_exclusive=4)
    changed = TerrainEnvironmentEventBackend(horizon_exclusive=4)
    events = (
        storm_event("storm-start", 0, "start"),
        storm_event("storm-end", 3, "end"),
    )
    for event in events:
        first.schedule(event)
        second.schedule(event)
    changed.schedule(events[0])
    changed.schedule(storm_event("storm-end", 2, "end"))

    assert first.plan_fingerprint == second.plan_fingerprint
    assert first.plan_fingerprint != changed.plan_fingerprint
    assert len(first.plan_fingerprint) == 64


def test_event_plan_fingerprint_is_persisted_in_runtime_checkpoint_manifest():
    simulation = TerrainEnvironmentSimulation()
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=4,
        simulation=simulation,
    )
    backend.schedule(storm_event("storm-start", 0, "start"))
    backend.schedule(storm_event("storm-end", 3, "end"))
    backend.start()
    backend.advance_to(1)

    checkpoint = simulation.checkpoint_run(backend.run_id)
    manifest = json.loads(checkpoint.run_manifest)

    assert manifest["source_config_fingerprint"] == backend.plan_fingerprint

    restored = TerrainEnvironmentSimulation()
    restored_snapshot = restored.restore_checkpoint(checkpoint)
    continued_checkpoint = restored.checkpoint_run(restored_snapshot.run_id)
    continued_manifest = json.loads(continued_checkpoint.run_manifest)
    assert continued_manifest["source_config_fingerprint"] == backend.plan_fingerprint


def test_runner_binds_execution_mode_into_runtime_provenance_fingerprint():
    simulation = TerrainEnvironmentSimulation()
    plan = EnvironmentalEventPlan(
        (
            storm_event("storm-start", 0, "start"),
            storm_event("storm-end", 3, "end"),
        ),
        4,
        "single",
    )
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=4,
        simulation=simulation,
    )

    EnvironmentalEventRunner().run(plan, backend)
    checkpoint = simulation.checkpoint_run(backend.run_id)
    manifest = json.loads(checkpoint.run_manifest)

    assert manifest["source_config_fingerprint"] == backend.plan_fingerprint
    assert backend.plan_fingerprint != plan.fingerprint


def test_backend_provenance_fingerprint_changes_with_used_handler_version():
    class StormLifecycleV2(StormLifecycleEventHandler):
        handler_version = "4"

    default_backend = TerrainEnvironmentEventBackend(horizon_exclusive=4)
    revised_backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=4,
        handlers=EnvironmentalEventHandlerRegistry((StormLifecycleV2(),)),
    )
    events = (
        storm_event("storm-start", 0, "start"),
        storm_event("storm-end", 3, "end"),
    )
    for item in events:
        default_backend.schedule(item)
        revised_backend.schedule(item)

    assert default_backend.plan_fingerprint != revised_backend.plan_fingerprint


def test_spatial_rainfall_handler_validates_rectangular_non_negative_grid():
    handler = SpatialRainfallPulseEventHandler()
    event = EnvironmentalEvent.create(
        "spatial-rain",
        "spatial_rainfall_pulse",
        0,
        {"rainfall_mm_grid": [[0.0, 1.5], [None, 3.0]]},
    )

    assert handler.translate(event) == ((0.0, 1.5), (None, 3.0))

    for grid in ([], [[1.0], [1.0, 2.0]], [[-1.0]], [[True]], [["heavy"]]):
        invalid = EnvironmentalEvent.create(
            "invalid-spatial-rain",
            "spatial_rainfall_pulse",
            0,
            {"rainfall_mm_grid": grid},
        )
        with pytest.raises(ValueError):
            handler.translate(invalid)


def test_spatial_rainfall_pulse_is_grid_aligned_and_additive_with_uniform_pulse():
    grid = [[0.0 for _ in range(12)] for _ in range(9)]
    grid[4][5] = 5.0
    simulation = TerrainEnvironmentSimulation()
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=2,
        simulation=simulation,
    )
    backend.schedule(storm_event("storm-start", 0, "start"))
    backend.schedule(
        EnvironmentalEvent.create(
            "spatial-rain",
            "spatial_rainfall_pulse",
            0,
            {"rainfall_mm_grid": grid},
        )
    )
    second_grid = [[0.0 for _ in range(12)] for _ in range(9)]
    second_grid[4][5] = 3.0
    backend.schedule(
        EnvironmentalEvent.create(
            "spatial-rain-2",
            "spatial_rainfall_pulse",
            0,
            {"rainfall_mm_grid": second_grid},
        )
    )
    backend.schedule(
        EnvironmentalEvent.create(
            "uniform-rain",
            "rainfall_pulse",
            0,
            {"rainfall_mm": 2.0},
        )
    )
    backend.schedule(storm_event("storm-end", 1, "end"))
    created = backend.prepare()
    state = simulation._states[created.run_id]
    rainfall = state.process.rainfall_schedule_mm

    assert rainfall[0].values[4][5] == 18.0
    assert rainfall[0].values[0][0] == 2.0
    assert rainfall[1].values[4][5] == 0.0


@pytest.mark.parametrize(
    ("bad_cell", "message"),
    [
        ((0, 0), "no-data mask"),
        ((8, 11), "no-data mask"),
    ],
)
def test_spatial_rainfall_pulse_rejects_grid_no_data_mismatch(bad_cell, message):
    grid = [[0.0 for _ in range(12)] for _ in range(9)]
    grid[bad_cell[0]][bad_cell[1]] = None
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=2)
    backend.schedule(
        EnvironmentalEvent.create(
            "bad-spatial-rain",
            "spatial_rainfall_pulse",
            0,
            {"rainfall_mm_grid": grid},
        )
    )

    with pytest.raises(ValueError, match=message):
        backend.prepare()


def test_spatial_rainfall_pulse_is_recorded_with_grid_digest_and_summary():
    grid = [[0.0 for _ in range(12)] for _ in range(9)]
    grid[4][5] = 6.0
    plan = EnvironmentalEventPlan(
        (
            EnvironmentalEvent.create(
                "spatial-rain",
                "spatial_rainfall_pulse",
                0,
                {"rainfall_mm_grid": grid},
            ),
        ),
        2,
        "single",
    )
    result = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(horizon_exclusive=2),
    )
    recorded = next(
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "event"
        and record.observation.event_type == "spatial_rainfall_pulse_applied"
    )
    data = json.loads(recorded.data_json)

    assert recorded.event_id == "spatial-rain"
    assert data["valid_cell_count"] == 108
    assert data["max_rainfall_mm"] == 6.0
    assert len(data["grid_sha256"]) == 64


def test_spatial_rainfall_pulse_rejects_world_grid_dimension_mismatch():
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=2)
    backend.schedule(
        EnvironmentalEvent.create(
            "wrong-grid",
            "spatial_rainfall_pulse",
            0,
            {"rainfall_mm_grid": [[1.0, 2.0], [3.0, 4.0]]},
        )
    )

    with pytest.raises(ValueError, match="must match the world grid"):
        backend.prepare()


def track_update_event(
    event_id, tick, *, row, column, row_velocity=0.0, column_velocity=0.0
):
    return EnvironmentalEvent.create(
        event_id,
        "storm_track_update",
        tick,
        {
            "centre_row": row,
            "centre_column": column,
            "velocity_rows_per_tick": row_velocity,
            "velocity_columns_per_tick": column_velocity,
        },
    )


def test_storm_track_update_handler_requires_finite_model_grid_values():
    handler = StormTrackUpdateEventHandler()
    valid = track_update_event("track", 2, row=2.0, column=3.0)
    translated = handler.translate(valid)
    assert translated.centre_row == 2.0
    assert translated.centre_column == 3.0

    invalid = EnvironmentalEvent.create(
        "invalid-track",
        "storm_track_update",
        2,
        {
            "centre_row": True,
            "centre_column": 3.0,
            "velocity_rows_per_tick": 0.0,
            "velocity_columns_per_tick": 0.0,
        },
    )
    with pytest.raises(ValueError, match="numeric"):
        handler.translate(invalid)


def test_storm_track_update_changes_rainfall_footprint_and_is_recorded():
    simulation = TerrainEnvironmentSimulation()
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=5,
        simulation=simulation,
    )
    events = (
        storm_event("storm-start", 0, "start"),
        track_update_event("track-east", 2, row=2.0, column=3.0),
        storm_event("storm-end", 4, "end"),
    )
    plan = EnvironmentalEventPlan(events, 5, "sequential")
    result = EnvironmentalEventRunner().run(plan, backend)

    state = simulation._states[result.run_id]
    rainfall = state.process.rainfall_schedule_mm
    assert max(
        value for row in rainfall[2].values for value in row if value is not None
    ) == pytest.approx(8.0)
    peak_cells = [
        (row_index, column_index)
        for row_index, row in enumerate(rainfall[2].values)
        for column_index, value in enumerate(row)
        if value == pytest.approx(8.0)
    ]
    assert peak_cells == [(2, 3)]

    recorded = [
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "event"
        and record.observation.event_type == "storm_track_updated"
    ]
    assert len(recorded) == 1
    assert recorded[0].event_id == "track-east"
    assert json.loads(recorded[0].data_json) == {
        "centre_column": 3.0,
        "centre_row": 2.0,
        "coordinate_space": "model_grid_cells",
        "event_tick": 2,
        "storm_id": "demo-storm",
        "velocity_columns_per_tick": 0.0,
        "velocity_rows_per_tick": 0.0,
    }


def test_storm_track_updates_require_active_storm_and_distinct_ticks():
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=5)
    backend.schedule(track_update_event("track", 1, row=2.0, column=3.0))
    with pytest.raises(ValueError, match="explicit storm lifecycle"):
        backend.prepare()

    duplicate_backend = TerrainEnvironmentEventBackend(horizon_exclusive=5)
    duplicate_backend.schedule(storm_event("start", 0, "start"))
    duplicate_backend.schedule(track_update_event("track-a", 2, row=2.0, column=3.0))
    duplicate_backend.schedule(track_update_event("track-b", 2, row=3.0, column=4.0))
    duplicate_backend.schedule(storm_event("end", 4, "end"))
    with pytest.raises(ValueError, match="one track fix per tick"):
        duplicate_backend.prepare()


def test_storm_track_update_is_restored_without_duplicate_history():
    original = TerrainEnvironmentSimulation()
    events = (
        storm_event("storm-start-track-checkpoint", 0, "start"),
        track_update_event("track-before-checkpoint", 1, row=3.0, column=3.0),
        track_update_event("track-after-checkpoint", 3, row=2.0, column=4.0),
        storm_event("storm-end-track-checkpoint", 4, "end"),
    )
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=5,
        simulation=original,
    )
    for item in events:
        backend.schedule(item)
    backend.start()
    backend.advance_to(2)
    checkpoint = original.checkpoint_run(backend.run_id)

    restored = TerrainEnvironmentSimulation()
    snapshot = restored.restore_checkpoint(checkpoint)
    resumed_backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=5,
        simulation=restored,
    )
    resumed_backend.attach_restored_run(snapshot.run_id, events)
    restored.resume_run(snapshot.run_id)
    resumed_backend.advance_to(5)
    observation = resumed_backend.observe()

    track_ids = [
        record.observation.event_id
        for record in observation.history.records
        if record.kind == "event"
        and record.observation.event_type == "storm_track_updated"
    ]
    assert track_ids == ["track-before-checkpoint", "track-after-checkpoint"]
    assert observation.run.tick == 5


def drought_event(
    event_id,
    tick,
    action,
    *,
    precipitation_multiplier=None,
    evapotranspiration_mm_per_tick=None,
):
    payload = {"action": action}
    if precipitation_multiplier is not None:
        payload["precipitation_multiplier"] = precipitation_multiplier
    if evapotranspiration_mm_per_tick is not None:
        payload["evapotranspiration_mm_per_tick"] = evapotranspiration_mm_per_tick
    return EnvironmentalEvent.create(event_id, "drought_lifecycle", tick, payload)


def test_drought_handler_validates_prescribed_precipitation_and_et_forcing():
    handler = DroughtLifecycleEventHandler()
    valid = drought_event(
        "drought-start",
        1,
        "start",
        precipitation_multiplier=0.25,
        evapotranspiration_mm_per_tick=2.0,
    )
    translated = handler.translate(valid)
    assert translated.action == "start"
    assert translated.precipitation_multiplier == pytest.approx(0.25)
    assert translated.evapotranspiration_mm_per_tick == pytest.approx(2.0)
    with pytest.raises(ValueError, match="between zero and one"):
        handler.translate(
            drought_event(
                "bad-drought",
                1,
                "start",
                precipitation_multiplier=1.5,
                evapotranspiration_mm_per_tick=2.0,
            )
        )
    with pytest.raises(ValueError, match="non-negative"):
        handler.translate(
            drought_event(
                "bad-et",
                1,
                "start",
                precipitation_multiplier=0.25,
                evapotranspiration_mm_per_tick=-1.0,
            )
        )


def test_drought_lifecycle_scales_precipitation_and_applies_soil_water_et():
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=6)
    backend.schedule(storm_event("storm-start", 0, "start"))
    backend.schedule(
        drought_event(
            "drought-start",
            1,
            "start",
            precipitation_multiplier=0.25,
            evapotranspiration_mm_per_tick=1.0,
        )
    )
    backend.schedule(
        drought_event(
            "drought-intensify",
            2,
            "intensity_change",
            precipitation_multiplier=0.0,
            evapotranspiration_mm_per_tick=2.0,
        )
    )
    backend.schedule(drought_event("drought-end", 4, "end"))
    backend.schedule(storm_event("storm-end", 5, "end"))
    backend.prepare()
    backend.start()
    _, observation = backend.advance_to(6)
    records = observation.history.records
    drought_records = [
        record.observation
        for record in records
        if record.kind == "event"
        and record.observation.event_type.startswith("drought_")
    ]
    assert [record.event_type for record in drought_records] == [
        "drought_started",
        "drought_intensity_changed",
        "drought_ended",
    ]
    assert [record.event_id for record in drought_records] == [
        "drought-start",
        "drought-intensify",
        "drought-end",
    ]
    process_records = [
        record.observation
        for record in records
        if record.kind == "process"
        and record.observation.process_id == "environmental-water-step"
    ]
    drought_interval = next(record for record in process_records if record.tick == 2)
    diagnostics = json.loads(drought_interval.diagnostics_json)
    assert diagnostics["rainfall_input_mm"] == pytest.approx(0.0)
    assert diagnostics["evapotranspiration_demand_mm"] > 0.0
    assert diagnostics["actual_evapotranspiration_mm"] > 0.0


def test_drought_forcing_schedule_restores_without_duplicate_event_history():
    original = TerrainEnvironmentSimulation()
    events = (
        storm_event("storm-start-restore", 0, "start"),
        drought_event(
            "drought-start-restore",
            1,
            "start",
            precipitation_multiplier=0.25,
            evapotranspiration_mm_per_tick=1.0,
        ),
        drought_event(
            "drought-intensify-restore",
            2,
            "intensity_change",
            precipitation_multiplier=0.0,
            evapotranspiration_mm_per_tick=2.0,
        ),
        drought_event("drought-end-restore", 4, "end"),
        storm_event("storm-end-restore", 5, "end"),
    )
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=6,
        simulation=original,
    )
    for event in events:
        backend.schedule(event)
    backend.start()
    backend.advance_to(3)
    checkpoint = original.checkpoint_run(backend.run_id)

    restored = TerrainEnvironmentSimulation()
    snapshot = restored.restore_checkpoint(checkpoint)
    resumed = TerrainEnvironmentEventBackend(
        horizon_exclusive=6,
        simulation=restored,
    )
    resumed.attach_restored_run(snapshot.run_id, events)
    restored.resume_run(snapshot.run_id)
    _, observation = resumed.advance_to(6)

    drought_events = [
        record.observation
        for record in observation.history.records
        if record.kind == "event"
        and record.observation.event_type.startswith("drought_")
    ]
    assert [event.event_id for event in drought_events] == [
        "drought-start-restore",
        "drought-intensify-restore",
        "drought-end-restore",
    ]
    tick_three = next(
        record.observation
        for record in observation.history.records
        if record.kind == "process"
        and record.observation.process_id == "environmental-water-step"
        and record.observation.tick == 3
    )
    diagnostics = json.loads(tick_three.diagnostics_json)
    assert diagnostics["rainfall_input_mm"] == pytest.approx(0.0)
    assert diagnostics["actual_evapotranspiration_mm"] > 0.0


def test_multiple_storm_lifecycles_are_independent_and_recorded_in_plan_order():
    plan = EnvironmentalEventPlan(
        (
            storm_event("alpha-start", 0, "start", storm_id="alpha"),
            storm_event("beta-start", 0, "start", storm_id="beta"),
            storm_event("alpha-end", 2, "end", storm_id="alpha"),
            storm_event("beta-end", 3, "end", storm_id="beta"),
        ),
        4,
        "single",
    )
    result = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(horizon_exclusive=4),
    )
    storm_events = [
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "event"
        and record.observation.event_type
        in {
            "storm_started",
            "storm_intensity_changed",
            "storm_ended",
        }
    ]
    assert [item.event_id for item in storm_events] == [
        "alpha-start",
        "beta-start",
        "alpha-end",
        "beta-end",
    ]
    assert [json.loads(item.data_json)["storm_id"] for item in storm_events] == [
        "alpha",
        "beta",
        "alpha",
        "beta",
    ]


def test_multiple_storm_rainfall_composition_policy_changes_overlap_field():
    events = (
        storm_event("alpha-start", 0, "start", storm_id="alpha"),
        storm_event("beta-start", 0, "start", storm_id="beta"),
        storm_event("alpha-end", 2, "end", storm_id="alpha"),
        storm_event("beta-end", 2, "end", storm_id="beta"),
    )
    plan = EnvironmentalEventPlan(events, 3, "single")
    additive = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(
            horizon_exclusive=3,
            storm_composition_policy="additive",
        ),
    )
    maximum = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(
            horizon_exclusive=3,
            storm_composition_policy="maximum",
        ),
    )
    additive_input = next(
        json.loads(record.observation.diagnostics_json)["rainfall_input_mm"]
        for record in additive.final_observation.history.records
        if record.kind == "process" and record.observation.tick == 0
    )
    maximum_input = next(
        json.loads(record.observation.diagnostics_json)["rainfall_input_mm"]
        for record in maximum.final_observation.history.records
        if record.kind == "process" and record.observation.tick == 0
    )
    assert additive_input == pytest.approx(maximum_input * 2.0)


def test_track_updates_are_scoped_to_independent_storm_ids():
    plan = EnvironmentalEventPlan(
        (
            storm_event("alpha-start", 0, "start", storm_id="alpha"),
            storm_event("beta-start", 0, "start", storm_id="beta"),
            EnvironmentalEvent.create(
                "alpha-track",
                "storm_track_update",
                1,
                {
                    "storm_id": "alpha",
                    "centre_row": 3.0,
                    "centre_column": 4.0,
                    "velocity_rows_per_tick": 0.0,
                    "velocity_columns_per_tick": 0.5,
                },
            ),
            EnvironmentalEvent.create(
                "beta-track",
                "storm_track_update",
                1,
                {
                    "storm_id": "beta",
                    "centre_row": 6.0,
                    "centre_column": 7.0,
                    "velocity_rows_per_tick": 0.0,
                    "velocity_columns_per_tick": -0.25,
                },
            ),
            EnvironmentalEvent.create(
                "shared-rain",
                "rainfall_pulse",
                1,
                {"rainfall_mm": 1.0},
            ),
            storm_event("alpha-end", 3, "end", storm_id="alpha"),
            storm_event("beta-end", 3, "end", storm_id="beta"),
        ),
        4,
        "concurrent",
    )
    result = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(horizon_exclusive=4),
    )
    tracks = [
        record.observation
        for record in result.final_observation.history.records
        if record.kind == "event"
        and record.observation.event_type == "storm_track_updated"
    ]
    assert [item.event_id for item in tracks] == ["alpha-track", "beta-track"]
    assert [json.loads(item.data_json)["storm_id"] for item in tracks] == [
        "alpha",
        "beta",
    ]


def test_multiple_storm_checkpoint_restore_preserves_future_events_without_duplicates():
    original = TerrainEnvironmentSimulation()
    events = (
        EnvironmentalEvent.create(
            "alpha-start",
            "storm_lifecycle",
            0,
            {
                "action": "start",
                "storm_id": "alpha",
                "centre_row": 2.0,
                "centre_column": 3.0,
                "radius_cells": 2.0,
                "peak_rainfall_mm_per_tick": 6.0,
                "velocity_rows_per_tick": 0.0,
                "velocity_columns_per_tick": 0.25,
                "initial_intensity_multiplier": 1.2,
            },
        ),
        storm_event("beta-start", 0, "start", storm_id="beta"),
        storm_event(
            "alpha-intensity-before",
            1,
            "intensity_change",
            1.5,
            storm_id="alpha",
        ),
        EnvironmentalEvent.create(
            "alpha-track-before",
            "storm_track_update",
            1,
            {
                "storm_id": "alpha",
                "centre_row": 3.0,
                "centre_column": 4.0,
                "velocity_rows_per_tick": 0.0,
                "velocity_columns_per_tick": 0.5,
            },
        ),
        EnvironmentalEvent.create(
            "beta-track-after",
            "storm_track_update",
            3,
            {
                "storm_id": "beta",
                "centre_row": 6.0,
                "centre_column": 7.0,
                "velocity_rows_per_tick": 0.0,
                "velocity_columns_per_tick": -0.25,
            },
        ),
        storm_event("alpha-end", 4, "end", storm_id="alpha"),
        storm_event("beta-end", 5, "end", storm_id="beta"),
    )
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=6, simulation=original)
    for event in events:
        backend.schedule(event)
    backend.start()
    backend.advance_to(2)
    checkpoint = original.checkpoint_run(backend.run_id)

    restored = TerrainEnvironmentSimulation()
    snapshot = restored.restore_checkpoint(checkpoint)
    resumed = TerrainEnvironmentEventBackend(horizon_exclusive=6, simulation=restored)
    resumed.attach_restored_run(snapshot.run_id, events)
    restored.resume_run(snapshot.run_id)
    resumed.advance_to(6)
    observation = resumed.observe()
    storm_ids = [
        record.observation.event_id
        for record in observation.history.records
        if record.kind == "event"
        and record.observation.event_type
        in {"storm_started", "storm_intensity_changed", "storm_ended"}
    ]
    track_ids = [
        record.observation.event_id
        for record in observation.history.records
        if record.kind == "event"
        and record.observation.event_type == "storm_track_updated"
    ]
    assert storm_ids == [
        "alpha-start",
        "beta-start",
        "alpha-intensity-before",
        "alpha-end",
        "beta-end",
    ]
    assert track_ids == ["alpha-track-before", "beta-track-after"]
    assert observation.run.tick == 6


def test_independent_storms_accept_distinct_initial_conditions():
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=4)
    backend.schedule(
        EnvironmentalEvent.create(
            "alpha-start",
            "storm_lifecycle",
            0,
            {
                "action": "start",
                "storm_id": "alpha",
                "centre_row": 1.0,
                "centre_column": 1.0,
                "radius_cells": 1.0,
                "peak_rainfall_mm_per_tick": 5.0,
                "velocity_rows_per_tick": 0.0,
                "velocity_columns_per_tick": 0.0,
                "initial_intensity_multiplier": 1.0,
            },
        )
    )
    backend.schedule(
        EnvironmentalEvent.create(
            "beta-start",
            "storm_lifecycle",
            0,
            {
                "action": "start",
                "storm_id": "beta",
                "centre_row": 7.0,
                "centre_column": 10.0,
                "radius_cells": 1.0,
                "peak_rainfall_mm_per_tick": 9.0,
                "velocity_rows_per_tick": 0.0,
                "velocity_columns_per_tick": 0.0,
                "initial_intensity_multiplier": 1.0,
            },
        )
    )
    backend.schedule(storm_event("alpha-end", 2, "end", storm_id="alpha"))
    backend.schedule(storm_event("beta-end", 3, "end", storm_id="beta"))
    created = backend.prepare()
    state = backend._simulation._states[created.run_id]
    rainfall = state.process.rainfall_schedule_mm[0]
    assert rainfall.values[1][1] == pytest.approx(5.0)
    assert rainfall.values[7][10] == pytest.approx(9.0)
    assert state.process.storm.centre_row == pytest.approx(1.0)
    assert state.process.storm.centre_column == pytest.approx(1.0)
    backend.start()
    _, observation = backend.advance_to(1)
    starts = [
        record.observation
        for record in observation.history.records
        if record.kind == "event" and record.observation.event_type == "storm_started"
    ]
    assert [
        json.loads(item.data_json)["initial_state"]["centre_row"] for item in starts
    ] == [1.0, 7.0]


def test_mixed_same_tick_event_history_preserves_global_plan_order():
    plan = EnvironmentalEventPlan(
        (
            storm_event("storm-start", 0, "start", storm_id="alpha"),
            EnvironmentalEvent.create(
                "rainfall-first",
                "rainfall_pulse",
                0,
                {"rainfall_mm": 2.0},
            ),
            drought_event(
                "drought-start",
                0,
                "start",
                precipitation_multiplier=0.5,
                evapotranspiration_mm_per_tick=1.0,
            ),
            storm_event("storm-end", 2, "end", storm_id="alpha"),
            drought_event("drought-end", 2, "end"),
        ),
        3,
        "concurrent",
    )
    result = EnvironmentalEventRunner().run(
        plan,
        TerrainEnvironmentEventBackend(horizon_exclusive=3),
    )
    same_tick_ids = [
        record.observation.event_id
        for record in result.final_observation.history.records
        if record.kind == "event" and record.observation.tick == 0
    ]
    assert same_tick_ids == ["storm-start", "rainfall-first", "drought-start"]


@pytest.mark.parametrize(
    "payload",
    [
        {"action": "start", "unexpected": True},
        {"action": "start", "storm_id": "alpha", "centre_row": True},
        {"action": "start", "storm_id": "alpha", "radius_cells": 0},
        {"action": "start", "storm_id": ""},
        {"action": "end", "storm_id": "alpha", "centre_row": 1.0},
        {"action": "intensity_change", "storm_id": "alpha", "intensity_multiplier": -1},
    ],
)
def test_storm_lifecycle_handler_rejects_invalid_identity_and_initial_conditions(
    payload,
):
    event = EnvironmentalEvent.create("invalid-storm", "storm_lifecycle", 0, payload)
    with pytest.raises(ValueError):
        StormLifecycleEventHandler().translate(event)


def test_storm_lifecycle_handler_rejects_non_string_action():
    event = EnvironmentalEvent.create(
        "invalid-action", "storm_lifecycle", 0, {"action": ["start"]}
    )
    with pytest.raises(ValueError, match="action must be"):
        StormLifecycleEventHandler().translate(event)


def test_imported_world_spatial_rainfall_uses_exact_grid_and_nodata_mask():
    world = World(
        "imported-small-world",
        GridSpec(
            rows=4,
            columns=6,
            cell_size_m=50.0,
            origin_x_m=1000.0,
            origin_y_m=2000.0,
            crs="EPSG:3857",
        ),
        RasterLayer(
            "elevation",
            "elevation",
            "m",
            (
                (10.0, 10.0, 10.0, 10.0, 10.0, 10.0),
                (10.0, 10.0, 10.0, 10.0, 10.0, 10.0),
                (10.0, 10.0, None, 10.0, 10.0, 10.0),
                (10.0, 10.0, 10.0, 10.0, 10.0, 10.0),
            ),
        ),
        (),
    )
    plan = EnvironmentalEventPlan(
        (
            EnvironmentalEvent.create(
                "start",
                "storm_lifecycle",
                0,
                {
                    "action": "start",
                    "storm_id": "imported-storm",
                    "centre_row": 1.0,
                    "centre_column": 1.0,
                    "radius_cells": 1.0,
                    "peak_rainfall_mm_per_tick": 4.0,
                    "velocity_rows_per_tick": 0.0,
                    "velocity_columns_per_tick": 0.0,
                },
            ),
            EnvironmentalEvent.create(
                "spatial-rain",
                "spatial_rainfall_pulse",
                1,
                {
                    "rainfall_mm_grid": [
                        [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                        [0.0, 2.0, 0.0, 0.0, 0.0, 0.0],
                        [0.0, 0.0, None, 0.0, 0.0, 0.0],
                        [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                    ]
                },
            ),
            storm_event("end", 3, "end", storm_id="imported-storm"),
        ),
        4,
        "sequential",
    )
    simulation = TerrainEnvironmentSimulation()
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=4,
        simulation=simulation,
        world=world,
    )
    result = EnvironmentalEventRunner().run(plan, backend)
    state = simulation._states[result.run_id]
    assert state.world.world_id == "imported-small-world"
    assert state.process.rainfall_schedule_mm[1].shape == (4, 6)
    assert state.process.rainfall_schedule_mm[1].values[1][1] == pytest.approx(6.0)
    assert state.process.rainfall_schedule_mm[1].values[2][2] is None
    assert result.final_observation.environment.rasters[0].values[2][2] is None


def test_imported_world_drought_schedule_survives_checkpoint_restore():
    world = World(
        "imported-checkpoint-world",
        GridSpec(rows=4, columns=6, cell_size_m=50.0, crs="EPSG:3857"),
        RasterLayer(
            "elevation",
            "elevation",
            "m",
            (
                (10.0, 10.0, 10.0, 10.0, 10.0, 10.0),
                (10.0, 10.0, 10.0, 10.0, 10.0, 10.0),
                (10.0, 10.0, None, 10.0, 10.0, 10.0),
                (10.0, 10.0, 10.0, 10.0, 10.0, 10.0),
            ),
        ),
        (),
    )
    events = (
        storm_event("storm-start", 0, "start", storm_id="imported"),
        drought_event(
            "drought-start",
            1,
            "start",
            precipitation_multiplier=0.5,
            evapotranspiration_mm_per_tick=2.0,
        ),
        EnvironmentalEvent.create(
            "spatial-rain",
            "spatial_rainfall_pulse",
            1,
            {
                "rainfall_mm_grid": [
                    [0.0] * 6,
                    [0.0, 1.0, 0.0, 0.0, 0.0, 0.0],
                    [0.0, 0.0, None, 0.0, 0.0, 0.0],
                    [0.0] * 6,
                ]
            },
        ),
        storm_event("storm-end", 3, "end", storm_id="imported"),
        drought_event("drought-end", 3, "end"),
    )
    original = TerrainEnvironmentSimulation()
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=4, simulation=original, world=world
    )
    for event in events:
        backend.schedule(event)
    backend.start()
    backend.advance_to(2)
    checkpoint = original.checkpoint_run(backend.run_id)

    restored = TerrainEnvironmentSimulation()
    snapshot = restored.restore_checkpoint(checkpoint)
    resumed = TerrainEnvironmentEventBackend(
        horizon_exclusive=4, simulation=restored, world=world
    )
    resumed.attach_restored_run(snapshot.run_id, events)
    restored.resume_run(snapshot.run_id)
    resumed.advance_to(4)
    state = restored._states[snapshot.run_id]
    assert len(state.process.evapotranspiration_schedule_mm) == 4
    et_layer = state.process.evapotranspiration_schedule_mm[1]
    assert et_layer.semantic == "evapotranspiration_demand"
    assert et_layer.unit == "mm"
    assert et_layer.shape == (4, 6)
    assert et_layer.values[0][0] == pytest.approx(2.0)
    assert state.process.evapotranspiration_schedule_mm[1].values[2][2] is None


def test_backend_exposes_detached_sorted_versions_of_handlers_actually_used():
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=4)
    assert backend.handler_versions_used == {}

    backend.schedule(
        EnvironmentalEvent.create("rain", "rainfall_pulse", 0, {"rainfall_mm": 2.0})
    )
    used = backend.handler_versions_used
    assert used == {"rainfall_pulse": "1"}

    used["rainfall_pulse"] = "mutated"
    assert backend.handler_versions_used == {"rainfall_pulse": "1"}


def test_run_manifest_records_only_environmental_handlers_used_by_the_plan():
    simulation = TerrainEnvironmentSimulation()
    backend = TerrainEnvironmentEventBackend(
        horizon_exclusive=4,
        simulation=simulation,
    )
    backend.schedule(storm_event("provenance-start", 0, "start"))
    backend.schedule(
        EnvironmentalEvent.create(
            "provenance-rain",
            "rainfall_pulse",
            1,
            {"rainfall_mm": 2.0},
        )
    )
    backend.schedule(storm_event("provenance-end", 3, "end"))

    created = backend.prepare()
    manifest = simulation.run_manifest(created.run_id)

    assert dict(manifest.handler_versions_used) == {
        "rainfall_pulse": "1",
        "storm_lifecycle": "3",
    }
