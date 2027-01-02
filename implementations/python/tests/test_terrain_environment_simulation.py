"""Integration tests for runtime-owned terrain/environment observations."""

import json
from dataclasses import replace

import pytest

from social_dynamics_simulation.application.terrain_environment_simulation import (
    TerrainEnvironmentSimulation,
)
from social_dynamics_simulation.core.history.observations import ObservationHistory
from social_dynamics_simulation.core.observability import EventObservation
from social_dynamics_simulation.core.process_composition import (
    ProcessComponentSpec,
    ProcessFactoryRegistration,
)
from social_dynamics_simulation.environment.processes.step import (
    EnvironmentalProcessConfig,
)
from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.environment.storms.scheduler_events import (
    StormLifecycleEvent,
)
from social_dynamics_simulation.environment.water.river_floodplain_config import (
    RiverFloodplainConfiguration,
)
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from social_dynamics_simulation.geography.rivers.reach_network import RiverReachLink
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer, World


def test_runtime_advance_publishes_same_run_and_boundary_tick_snapshot():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run(rng_seed=42)
    simulation.start_run(created.run_id)

    result, observed = simulation.advance_run(created.run_id, 3)

    assert result.resulting_tick == 3
    assert observed.run.run_id == created.run_id
    assert observed.environment.run_id == created.run_id
    assert observed.run.tick == observed.environment.tick == 3
    assert [record.observation.tick for record in observed.history.records] == [
        0,
        0,
        1,
        2,
    ]
    assert [record.kind for record in observed.history.records] == [
        "event",
        "process",
        "process",
        "process",
    ]
    assert observed.history.records[0].observation.event_type == "storm_started"
    assert observed.environment.rasters[0].layer_id == "elevation"
    assert json.loads(observed.history.records[-1].observation.diagnostics_json)[
        "water_balance_error_mm"
    ] == pytest.approx(0.0)


def test_event_observation_must_be_recorded_at_current_safe_point():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run()
    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, 2)

    event = EventObservation(
        schema_version="sds-event-observation-v1",
        event_id="storm-intensity-change-2",
        run_id=created.run_id,
        tick=2,
        event_type="storm_intensity_changed",
        label="Storm intensity changed",
        source_subsystem="storm_model",
        data_schema_version="storm-event-v1",
        data_json='{"multiplier": 1.5}',
    )
    simulation.record_event(created.run_id, event)

    page = simulation.observe(created.run_id).history
    assert [record.kind for record in page.records] == [
        "event",
        "process",
        "process",
        "event",
    ]
    assert page.records[-1].observation.tick == 2

    stale = EventObservation(
        schema_version="sds-event-observation-v1",
        event_id="stale-event",
        run_id=created.run_id,
        tick=1,
        event_type="storm_started",
        label="Storm started",
        source_subsystem="storm_model",
        data_schema_version="storm-event-v1",
        data_json="{}",
    )
    with pytest.raises(ValueError, match="safe-point tick"):
        simulation.record_event(created.run_id, stale)


def test_pause_resume_and_advance_keep_observation_ticks_contiguous():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run()
    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, 2)
    paused = simulation.pause_run(created.run_id)
    assert paused.state == "paused"
    simulation.resume_run(created.run_id)

    _, observed = simulation.advance_run(created.run_id, 4)

    assert observed.run.tick == 4
    assert [
        record.observation.tick
        for record in observed.history.records
        if record.kind == "process"
    ] == [0, 1, 2, 3]


def test_two_runs_have_separate_histories_and_world_snapshots():
    simulation = TerrainEnvironmentSimulation()
    first = simulation.create_demo_run(rng_seed=10)
    second = simulation.create_demo_run(rng_seed=11)
    simulation.start_run(first.run_id)
    simulation.start_run(second.run_id)
    simulation.advance_run(first.run_id, 2)
    simulation.advance_run(second.run_id, 1)

    first_view = simulation.observe(first.run_id)
    second_view = simulation.observe(second.run_id)

    assert first_view.environment.run_id != second_view.environment.run_id
    assert first_view.environment.tick == 2
    assert second_view.environment.tick == 1
    assert len(first_view.history.records) == 3
    assert len(second_view.history.records) == 2


def test_observation_history_json_round_trip_preserves_typed_records():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run()
    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, 2)
    event = EventObservation(
        schema_version="sds-event-observation-v1",
        event_id="event-round-trip",
        run_id=created.run_id,
        tick=2,
        event_type="storm_intensity_changed",
        label="Storm intensity changed",
        source_subsystem="storm_model",
        data_schema_version="storm-event-v1",
        data_json='{"multiplier": 1.5}',
        related_feature_ids=("river-main",),
    )
    simulation.record_event(created.run_id, event)
    original = simulation.observe(created.run_id).history
    encoded = simulation._states[created.run_id].observations.history.to_json()

    restored = ObservationHistory.from_json(encoded)

    assert restored == simulation._states[created.run_id].observations.history
    assert [record.kind for record in restored.records] == [
        "event",
        "process",
        "process",
        "event",
    ]
    assert restored.records[-1].observation.related_feature_ids == ("river-main",)
    assert (
        json.loads(restored.to_json())["schema_version"] == "sds-observation-history-v1"
    )
    assert original.snapshot_count == len(restored.records)


def test_history_restore_rejects_mismatched_run_identity():
    history = ObservationHistory("run-a")
    encoded = history.to_json().replace('"run-a"', '"run-b"')
    with pytest.raises(ValueError, match="run_id"):
        restored = ObservationHistory.from_json(encoded)
        restored.append(
            "bad",
            EventObservation(
                "sds-event-observation-v1",
                "event-1",
                "run-a",
                0,
                "storm_started",
                "Storm started",
                "storm_model",
                "storm-event-v1",
                "{}",
            ),
        )


def test_checkpoint_restore_continuation_matches_uninterrupted_run():
    uninterrupted = TerrainEnvironmentSimulation()
    full_run = uninterrupted.create_demo_run(rng_seed=24680, route_runoff=True)
    uninterrupted.start_run(full_run.run_id)
    _, expected = uninterrupted.advance_run(full_run.run_id, 8)

    first_segment = TerrainEnvironmentSimulation()
    split_run = first_segment.create_demo_run(rng_seed=24680, route_runoff=True)
    first_segment.start_run(split_run.run_id)
    _, before_checkpoint = first_segment.advance_run(split_run.run_id, 3)
    checkpoint = first_segment.checkpoint_run(split_run.run_id)

    # Exercise the portable envelope boundary rather than passing an in-memory
    # Python object graph to the restore path.
    from social_dynamics_simulation.core.persistence.checkpointing import (
        CheckpointEnvelope,
    )

    portable = CheckpointEnvelope.from_json(checkpoint.to_json())
    restored_simulation = TerrainEnvironmentSimulation()
    restored = restored_simulation.restore_checkpoint(portable)

    assert restored.run_id == split_run.run_id
    assert restored.tick == 3
    assert restored.state == "paused"
    restored_simulation.resume_run(restored.run_id)
    _, actual = restored_simulation.advance_run(restored.run_id, 8)

    assert actual.environment == replace(
        expected.environment,
        run_id=actual.environment.run_id,
        rasters=tuple(
            replace(raster, run_id=actual.environment.run_id)
            for raster in expected.environment.rasters
        ),
    )
    expected_records = tuple(
        replace(
            record,
            observation=replace(
                record.observation, run_id=actual.history.records[0].observation.run_id
            ),
        )
        for record in expected.history.records
    )
    assert actual.history.records == expected_records
    assert actual.history.snapshot_count == expected.history.snapshot_count
    assert [record.observation.tick for record in actual.history.records] == [
        0,
        0,
        1,
        2,
        3,
        3,
        4,
        5,
        6,
        7,
        7,
    ]
    assert [record.kind for record in actual.history.records] == [
        "event",
        "process",
        "process",
        "process",
        "event",
        "process",
        "process",
        "process",
        "process",
        "event",
        "process",
    ]
    assert [
        record.observation.event_type
        for record in actual.history.records
        if record.kind == "event"
    ] == ["storm_started", "storm_intensity_changed", "storm_ended"]
    assert before_checkpoint.history.snapshot_count == 4


def test_storm_lifecycle_events_are_emitted_by_the_fixed_step_run():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run()
    simulation.start_run(created.run_id)

    _, observed = simulation.advance_run(created.run_id, 8)

    events = [
        record.observation
        for record in observed.history.records
        if record.kind == "event"
    ]
    assert [(event.tick, event.event_type) for event in events] == [
        (0, "storm_started"),
        (3, "storm_intensity_changed"),
        (7, "storm_ended"),
    ]
    process_at_end = next(
        record.observation
        for record in observed.history.records
        if record.kind == "process" and record.observation.tick == 7
    )
    diagnostics = json.loads(process_at_end.diagnostics_json)
    assert diagnostics["storm_active"] is False
    assert diagnostics["storm_intensity_multiplier"] == pytest.approx(1.5)
    assert diagnostics["lifecycle_event_ids"] == ["storm-lifecycle:demo-storm:7:end"]


def test_checkpoint_restore_preserves_routed_run_configuration():
    source = TerrainEnvironmentSimulation()
    created = source.create_demo_run(
        rng_seed=97531,
        route_runoff=True,
        boundary_cells_are_outlets=True,
    )
    source.start_run(created.run_id)
    source.advance_run(created.run_id, 2)
    checkpoint = source.checkpoint_run(created.run_id)

    restored = TerrainEnvironmentSimulation()
    restored_snapshot = restored.restore_checkpoint(checkpoint)
    restored.resume_run(restored_snapshot.run_id)
    _, observed = restored.advance_run(restored_snapshot.run_id, 4)

    assert observed.run.tick == 4
    assert observed.history.snapshot_count == 6


def test_checkpoint_restore_rejects_corrupt_or_unsupported_scenario_codec():
    source = TerrainEnvironmentSimulation()
    created = source.create_demo_run()
    source.start_run(created.run_id)
    checkpoint = source.checkpoint_run(created.run_id)

    from social_dynamics_simulation.core.persistence.checkpointing import (
        CheckpointEnvelope,
    )

    payload = json.loads(checkpoint.to_json())
    payload["checkpoint"]["model_state"]["terrain_environment"]["payload"][
        "scenario_id"
    ] = "unknown-scenario"
    import hashlib

    body = payload["checkpoint"]
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False)
    payload["sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    altered = CheckpointEnvelope.from_json(
        json.dumps(payload, sort_keys=True, separators=(",", ":"))
    )

    with pytest.raises(Exception, match="unsupported terrain environment scenario"):
        TerrainEnvironmentSimulation().restore_checkpoint(altered)


def test_rainfall_river_floodplain_scenario_publishes_coupled_raster_and_history():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run(scenario_id="river_floodplain")
    simulation.start_run(created.run_id)
    _, observed = simulation.advance_run(created.run_id, 12)

    rasters = {item.layer_id: item for item in observed.environment.rasters}
    assert "floodplain_water_depth" in rasters
    floodplain = rasters["floodplain_water_depth"]
    assert floodplain.semantic == "floodplain_water_depth"
    assert floodplain.unit == "m"
    assert any(
        value is not None and value > 0 for row in floodplain.values for value in row
    )
    extent = rasters["floodplain_inundation_extent"]
    assert extent.semantic == "floodplain_inundation_extent"
    assert extent.unit == "1"

    river_records = [
        record
        for record in observed.history.records
        if record.kind == "process"
        and record.observation.process_id == "rainfall-river-floodplain"
    ]
    assert len(river_records) == 12
    diagnostics = [
        json.loads(record.observation.diagnostics_json) for record in river_records
    ]
    assert any(item["assigned_runoff_volume_m3"] > 0 for item in diagnostics)
    assert any(item["overbank_volume_m3"] > 0 for item in diagnostics)
    assert any(item["inundated_cells"] for item in diagnostics)
    assert (
        sum(value == 1.0 for row in extent.values for value in row if value is not None)
        == diagnostics[-1]["inundated_cell_count"]
    )
    assert all(
        item["river_balance_error_m3"] == pytest.approx(0.0) for item in diagnostics
    )
    assert all(
        item["floodplain_balance_error_m3"] == pytest.approx(0.0, abs=1e-8)
        for item in diagnostics
    )
    assert any(item["channel_outflow_volume_m3"] > 0.0 for item in diagnostics[8:12])
    assert all(
        item["floodplain_drainage_volume_m3"] == pytest.approx(0.001)
        for item in diagnostics[8:12]
    )
    storage = [item["floodplain_storage_m3"] for item in diagnostics]
    assert any(after < before for before, after in zip(storage[8:11], storage[9:12]))
    assert all(item["channel_storage_m3"] >= 0.0 for item in diagnostics)


def test_rainfall_river_floodplain_checkpoint_continuation_matches_uninterrupted_run():
    source = TerrainEnvironmentSimulation()
    created = source.create_demo_run(
        rng_seed=7123,
        scenario_id="river_floodplain",
        boundary_cells_are_outlets=True,
    )
    source.start_run(created.run_id)
    source.advance_run(created.run_id, 5)
    checkpoint = source.checkpoint_run(created.run_id)

    restored = TerrainEnvironmentSimulation()
    restored_snapshot = restored.restore_checkpoint(checkpoint)
    restored.resume_run(restored_snapshot.run_id)

    _, uninterrupted = source.advance_run(created.run_id, 10)
    _, continued = restored.advance_run(restored_snapshot.run_id, 10)
    assert continued.environment.rasters == uninterrupted.environment.rasters
    assert continued.history.records == uninterrupted.history.records


def test_rainfall_river_floodplain_scenario_rejects_conflicting_routing_options():
    with pytest.raises(ValueError, match="owns D8 runoff routing"):
        TerrainEnvironmentSimulation().create_demo_run(
            scenario_id="river_floodplain", route_runoff=True
        )


def test_spatial_soil_scenario_exposes_capacity_layers_and_applies_them():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run(scenario_id="spatial_soil")
    state = simulation._states[created.run_id]
    assert state.process.config.infiltration_capacity_by_cell_mm is not None
    assert state.process.config.soil_capacity_by_cell_mm is not None

    simulation.start_run(created.run_id)
    _, observed = simulation.advance_run(created.run_id, 1)

    rasters = {item.layer_id: item for item in observed.environment.rasters}
    infiltration = rasters["infiltration_capacity"]
    soil_capacity = rasters["soil_water_capacity"]
    assert infiltration.unit == soil_capacity.unit == "mm"
    assert infiltration.values[4][4] == pytest.approx(0.5)
    assert infiltration.values[4][6] == pytest.approx(4.0)
    assert soil_capacity.values[4][4] == pytest.approx(3.0)
    assert soil_capacity.values[4][6] == pytest.approx(12.0)
    soil = rasters["soil_moisture"]
    assert soil.values[4][4] < soil.values[4][6]
    assert all(value is None or value >= 0 for row in soil.values for value in row)


def test_spatial_soil_scenario_checkpoint_reconstructs_spatial_properties():
    source = TerrainEnvironmentSimulation()
    created = source.create_demo_run(scenario_id="spatial_soil", rng_seed=9081)
    source.start_run(created.run_id)
    source.advance_run(created.run_id, 2)
    checkpoint = source.checkpoint_run(created.run_id)

    restored = TerrainEnvironmentSimulation()
    restored_snapshot = restored.restore_checkpoint(checkpoint)
    restored.resume_run(restored_snapshot.run_id)
    _, continued = restored.advance_run(created.run_id, 4)
    _, uninterrupted = source.advance_run(created.run_id, 4)

    assert continued.environment.rasters == uninterrupted.environment.rasters
    assert continued.history.records == uninterrupted.history.records


def _small_non_square_world():
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (10.0, 9.0, None, 7.0, 8.0),
            (9.0, 8.0, None, 6.0, 7.0),
            (8.0, 7.0, None, 5.0, 6.0),
        ),
    )
    return World("imported-test-world", GridSpec(3, 5, 250.0), elevation, ())


def _environment_for(world):
    mask = world.elevation.values
    return EnvironmentalState(
        temperature_c=RasterLayer(
            "temperature",
            "temperature",
            "degC",
            tuple(
                tuple(None if value is None else 19.0 for value in row) for row in mask
            ),
        ),
        soil_moisture_mm=RasterLayer(
            "soil_moisture",
            "soil_moisture",
            "mm",
            tuple(
                tuple(None if value is None else 0.0 for value in row) for row in mask
            ),
        ),
        surface_water_mm=RasterLayer(
            "surface_water",
            "surface_water",
            "mm",
            tuple(
                tuple(None if value is None else 0.0 for value in row) for row in mask
            ),
        ),
    )


def _explicit_storm_plan():
    return (
        StormLifecycleEvent(0, "start"),
        StormLifecycleEvent(2, "intensity_change", 1.25),
        StormLifecycleEvent(4, "end"),
    )


def test_explicit_world_runtime_uses_non_square_world_and_preserves_no_data():
    world = _small_non_square_world()
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_world_run(
        world,
        _environment_for(world),
        StormState(
            "custom-storm",
            centre_row=1.0,
            centre_column=3.0,
            radius_cells=2.0,
            peak_rainfall_mm_per_tick=6.0,
            velocity_columns_per_tick=-0.25,
        ),
        EnvironmentalProcessConfig(2.0, 5.0, 3.0),
        _explicit_storm_plan(),
        rng_seed=991,
    )
    simulation.start_run(created.run_id)
    _, observed = simulation.advance_run(created.run_id, 3)

    assert observed.environment.rasters[0].values == world.elevation.values
    assert len(observed.environment.rasters[0].values) == 3
    assert len(observed.environment.rasters[0].values[0]) == 5
    assert observed.environment.rasters[0].values[0][2] is None
    process_record = next(
        record.observation
        for record in observed.history.records
        if record.kind == "process"
    )
    diagnostics = json.loads(process_record.diagnostics_json)
    assert diagnostics["storm_centre_before"] == {"row": 1.0, "column": 3.0}
    assert diagnostics["storm_centre_after"] == {"row": 1.0, "column": 2.75}
    assert diagnostics["lifecycle_event_ids"] == [
        "storm-lifecycle:custom-storm:0:start"
    ]


def test_explicit_world_runtime_rejects_environment_that_fills_world_no_data():
    world = _small_non_square_world()
    environment = _environment_for(world)
    invalid_soil = RasterLayer(
        "soil_moisture",
        "soil_moisture",
        "mm",
        tuple(tuple(0.0 for _ in row) for row in world.elevation.values),
    )
    invalid = EnvironmentalState(
        environment.temperature_c,
        invalid_soil,
        environment.surface_water_mm,
    )
    with pytest.raises(ValueError, match="preserve the world's no-data mask"):
        TerrainEnvironmentSimulation().create_world_run(
            world,
            invalid,
            StormState("custom-storm", 1.0, 3.0, 2.0, 6.0),
            EnvironmentalProcessConfig(2.0, 5.0, 3.0),
            _explicit_storm_plan(),
        )


def test_explicit_world_runtime_does_not_enable_demo_river_floodplain_topology():
    world = _small_non_square_world()
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_world_run(
        world,
        _environment_for(world),
        StormState("custom-storm", 1.0, 3.0, 2.0, 6.0),
        EnvironmentalProcessConfig(2.0, 5.0, 3.0),
        _explicit_storm_plan(),
    )
    state = simulation._states[created.run_id]
    assert state.world is world
    assert state.river_floodplain_process is None
    assert state.scenario_id == "custom_world"


def test_explicit_world_checkpoint_round_trip_without_hydrology():
    world = _small_non_square_world()
    source = TerrainEnvironmentSimulation()
    created = source.create_world_run(
        world,
        _environment_for(world),
        StormState("custom-storm", 1.0, 3.0, 2.0, 6.0),
        EnvironmentalProcessConfig(2.0, 5.0, 3.0),
        _explicit_storm_plan(),
        rng_seed=991,
    )
    source.start_run(created.run_id)
    source.advance_run(created.run_id, 2)
    checkpoint = source.checkpoint_run(created.run_id)

    from social_dynamics_simulation.core.persistence.checkpointing import (
        CheckpointEnvelope,
    )

    portable = CheckpointEnvelope.from_json(checkpoint.to_json())
    restored = TerrainEnvironmentSimulation()
    snapshot = restored.restore_checkpoint(portable)
    assert snapshot.run_id == created.run_id
    assert snapshot.tick == 2
    assert restored._states[snapshot.run_id].world == world
    restored.resume_run(snapshot.run_id)

    _, expected = source.advance_run(created.run_id, 6)
    _, actual = restored.advance_run(snapshot.run_id, 6)
    assert actual.environment == expected.environment
    assert actual.history.records == expected.history.records


def test_explicit_world_checkpoint_preserves_crs_provenance_and_hydrology():
    base = _small_non_square_world()
    metadata = GeographicSourceMetadata(
        source_id="synthetic-dem-01",
        provider="SDS test fixture",
        dataset="synthetic elevation",
        product_version="1",
        source_reference="https://example.invalid/dem",
        licence_id="CC0-1.0",
        attribution="Synthetic test data",
        source_checksum_sha256="a" * 64,
        source_crs="EPSG:32648",
        source_extent=(500000.0, 1800000.0, 501250.0, 1800750.0),
        source_resolution=(250.0, 250.0),
        source_nodata_encoding="null",
        source_semantic="elevation",
        representation_kind="raster",
        acquired_at="2027-01-01T00:00:00+00:00",
        vertical_reference_status="unknown",
        transformations=(
            GeographicTransformation(
                "reproject", "SDS test", "1", (("target_crs", "EPSG:32648"),)
            ),
        ),
    )
    world = replace(
        base,
        grid=replace(base.grid, crs="EPSG:32648"),
        elevation=replace(base.elevation, provenance=metadata),
    )
    soil_metadata = replace(
        metadata, source_id="synthetic-soil-01", source_semantic="soil_moisture"
    )
    surface_metadata = replace(
        metadata, source_id="synthetic-surface-01", source_semantic="surface_water"
    )
    initial_environment = _environment_for(world)
    environment = replace(
        initial_environment,
        soil_moisture_mm=replace(
            initial_environment.soil_moisture_mm, provenance=soil_metadata
        ),
        surface_water_mm=replace(
            initial_environment.surface_water_mm, provenance=surface_metadata
        ),
    )
    source = TerrainEnvironmentSimulation()
    created = source.create_world_run(
        world,
        environment,
        StormState(
            "portable-hydrology-storm",
            1.0,
            1.0,
            2.0,
            6.0,
            velocity_columns_per_tick=0.1,
        ),
        EnvironmentalProcessConfig(2.0, 5.0, 3.0),
        _explicit_storm_plan(),
        river_floodplain=_explicit_hydrology_config(world),
        rng_seed=314159,
    )
    source.start_run(created.run_id)
    source.advance_run(created.run_id, 2)
    checkpoint = source.checkpoint_run(created.run_id)

    from social_dynamics_simulation.core.persistence.checkpointing import (
        CheckpointEnvelope,
    )

    portable = CheckpointEnvelope.from_json(checkpoint.to_json())
    restored = TerrainEnvironmentSimulation()
    snapshot = restored.restore_checkpoint(portable)
    restored_state = restored._states[snapshot.run_id]
    assert restored_state.world == world
    assert restored_state.world.grid.crs == "EPSG:32648"
    assert restored_state.world.elevation.provenance == metadata
    assert (
        restored_state.process.environmental_state.soil_moisture_mm.provenance
        == soil_metadata
    )
    assert (
        restored_state.process.environmental_state.surface_water_mm.provenance
        == surface_metadata
    )
    assert restored_state.river_floodplain_process is not None
    assert restored_state.river_floodplain_process.reach_cells == (("main", ((1, 1),)),)
    restored.resume_run(snapshot.run_id)

    _, expected = source.advance_run(created.run_id, 6)
    _, actual = restored.advance_run(snapshot.run_id, 6)
    assert actual.environment == expected.environment
    assert actual.history.records == expected.history.records


def _explicit_hydrology_config(world):
    floodplain_cells = ((1, 3),)
    floodplain_state = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        tuple(
            tuple(
                0.0 if (row, column) in floodplain_cells else None
                for column in range(world.grid.columns)
            )
            for row in range(world.grid.rows)
        ),
    )
    return RiverFloodplainConfiguration(
        reach_cells=(("main", ((1, 1),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(RiverReachGeometry("main", 200.0, 2.0, 1.0, 0.75),),
        initial_reach_states=(RiverReachState("main", 0.0),),
        floodplain_state=floodplain_state,
        floodplain_cells=floodplain_cells,
        reach_outflow_schedule_m3=((("main", 0.0),),) * 8,
        floodplain_drainage_schedule_m3=(0.0,) * 8,
    )


def test_explicit_world_runtime_accepts_and_runs_caller_hydrology_topology():
    world = _small_non_square_world()
    config = _explicit_hydrology_config(world)
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_world_run(
        world,
        _environment_for(world),
        StormState("custom-storm", 1.0, 1.0, 2.0, 6.0),
        EnvironmentalProcessConfig(2.0, 5.0, 3.0),
        _explicit_storm_plan(),
        river_floodplain=config,
    )

    state = simulation._states[created.run_id]
    assert state.river_floodplain_process is not None
    assert state.river_floodplain_process.reach_cells == config.reach_cells
    assert state.river_floodplain_process.floodplain_cells == config.floodplain_cells
    assert {
        layer.layer_id
        for layer in simulation.observe(created.run_id).environment.rasters
    } >= {"floodplain_water_depth", "floodplain_inundation_extent"}

    simulation.start_run(created.run_id)
    _, observed = simulation.advance_run(created.run_id, 1)
    assert observed.run.tick == 1
    assert state.river_floodplain_process.steps_completed == 1


def test_explicit_hydrology_rejects_reach_cells_on_world_no_data():
    world = _small_non_square_world()
    config = replace(
        _explicit_hydrology_config(world),
        reach_cells=(("main", ((1, 2),)),),
    )

    with pytest.raises(ValueError, match="cannot occupy elevation no-data"):
        config.validate_for_world(world)


def test_explicit_hydrology_rejects_out_of_bounds_reach_cells():
    world = _small_non_square_world()
    config = replace(
        _explicit_hydrology_config(world),
        reach_cells=(("main", ((3, 5),)),),
    )

    with pytest.raises(ValueError, match="in-bounds integer pairs"):
        config.validate_for_world(world)


def test_explicit_hydrology_rejects_misaligned_floodplain_grid():
    world = _small_non_square_world()
    config = _explicit_hydrology_config(world)
    misaligned = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        ((0.0, None, None, None, None), (None, None, None, None, None)),
    )

    with pytest.raises(ValueError, match="grid-aligned"):
        replace(config, floodplain_state=misaligned).validate_for_world(world)


def test_explicit_hydrology_rejects_floodplain_values_outside_declared_cells():
    world = _small_non_square_world()
    config = _explicit_hydrology_config(world)
    values = [list(row) for row in config.floodplain_state.values]
    values[0][0] = 0.0
    invalid_state = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        tuple(tuple(row) for row in values),
    )

    with pytest.raises(ValueError, match="outside mapped cells must be no-data"):
        replace(config, floodplain_state=invalid_state).validate_for_world(world)


def test_explicit_hydrology_rejects_schedule_with_missing_reach():
    world = _small_non_square_world()
    config = replace(
        _explicit_hydrology_config(world),
        reach_outflow_schedule_m3=((("other", 0.0),),) * 8,
    )

    with pytest.raises(ValueError, match="invalid reach IDs"):
        config.validate_for_world(world)


def _explicit_rainfall_schedule(world, hours=6):
    valid_mask = world.elevation.values
    return tuple(
        RasterLayer(
            f"observed-rainfall-{tick}",
            "rainfall",
            "mm",
            tuple(
                tuple(None if value is None else float(tick + 1) for value in row)
                for row in valid_mask
            ),
        )
        for tick in range(hours)
    )


def test_explicit_world_runtime_consumes_observed_rainfall_schedule():
    world = _small_non_square_world()
    schedule = _explicit_rainfall_schedule(world)
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_world_run(
        world,
        _environment_for(world),
        StormState(
            "external-rainfall-storm",
            1.0,
            3.0,
            2.0,
            99.0,
        ),
        EnvironmentalProcessConfig(2.0, 5.0, 3.0),
        _explicit_storm_plan(),
        rainfall_schedule_mm=schedule,
    )
    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, 2)

    process = simulation._states[created.run_id].process
    assert process.last_result is not None
    assert process.last_result.rainfall_input_mm == schedule[1].values
    assert process.last_result.rainfall_input_mm[0][0] == pytest.approx(2.0)
    assert process.last_result.rainfall_input_mm[0][2] is None


def test_explicit_world_rainfall_schedule_must_preserve_world_no_data():
    world = _small_non_square_world()
    valid = _explicit_rainfall_schedule(world)[0]
    values = [list(row) for row in valid.values]
    values[0][2] = 0.0
    invalid = RasterLayer(
        "invalid-rainfall",
        "rainfall",
        "mm",
        tuple(tuple(row) for row in values),
    )
    with pytest.raises(ValueError, match="preserve world no-data mask"):
        TerrainEnvironmentSimulation().create_world_run(
            world,
            _environment_for(world),
            StormState("external-rainfall-storm", 1.0, 3.0, 2.0, 0.0),
            EnvironmentalProcessConfig(2.0, 5.0, 3.0),
            _explicit_storm_plan(),
            rainfall_schedule_mm=(invalid,),
        )


def test_explicit_world_checkpoint_preserves_rainfall_schedule():
    world = _small_non_square_world()
    schedule = _explicit_rainfall_schedule(world)
    provenance = GeographicSourceMetadata(
        source_id="era5-test",
        provider="ECMWF",
        dataset="ERA5 test rainfall",
        product_version="test",
        source_reference="https://doi.org/10.24381/cds.adbb2d47",
        licence_id="CC-BY-4.0",
        attribution="Contains modified Copernicus Climate Change Service information",
        source_checksum_sha256="d" * 64,
        source_crs="EPSG:4326",
        source_extent=(121.0, 5.0, 125.0, 9.0),
        source_resolution=(2.0, 2.0),
        source_nodata_encoding="None",
        source_semantic="rainfall",
        representation_kind="test-raster",
        acquired_at="2027-01-01T00:00:00+00:00",
        vertical_reference_status="not_applicable",
        transformations=(
            GeographicTransformation(
                "test transform", "SDS tests", "1", (("unit", "mm"),)
            ),
        ),
    )
    schedule = tuple(
        RasterLayer(
            layer.layer_id, layer.semantic, layer.unit, layer.values, provenance
        )
        for layer in schedule
    )
    source = TerrainEnvironmentSimulation()
    created = source.create_world_run(
        world,
        _environment_for(world),
        StormState("external-rainfall-storm", 1.0, 3.0, 2.0, 0.0),
        EnvironmentalProcessConfig(2.0, 5.0, 3.0),
        _explicit_storm_plan(),
        rainfall_schedule_mm=schedule,
        rng_seed=2201,
    )
    source.start_run(created.run_id)
    source.advance_run(created.run_id, 2)
    checkpoint = source.checkpoint_run(created.run_id)

    restored = TerrainEnvironmentSimulation()
    snapshot = restored.restore_checkpoint(checkpoint)
    restored.resume_run(snapshot.run_id)
    _, expected = source.advance_run(created.run_id, 5)
    _, actual = restored.advance_run(snapshot.run_id, 5)

    assert actual.environment.rasters == expected.environment.rasters
    assert actual.history.records == expected.history.records
    restored_schedule = restored._states[snapshot.run_id].process.rainfall_schedule_mm
    assert restored_schedule == schedule
    assert restored_schedule[0].provenance == provenance


def test_scenario_process_composition_is_dependency_ordered_and_in_manifest():
    for scenario_id, expected in (
        ("valley_storm", ["environmental-water-step"]),
        (
            "river_floodplain",
            ["environmental-water-step", "river-floodplain-coupling"],
        ),
    ):
        simulation = TerrainEnvironmentSimulation()
        created = simulation.create_demo_run(scenario_id=scenario_id)
        state = simulation._states[created.run_id]
        plan = state.process_composition_plan
        assert plan is not None
        assert [item.component_id for item in plan.ordered_components()] == expected
        assert (
            simulation._runtime.run_manifest(created.run_id).source_config_fingerprint
            == plan.fingerprint
        )


class _UserCounterProcess:
    name = "user_counter"
    stage = 40
    process_protocol_version = "user-counter-v1"

    def __init__(self, observed_ticks=None):
        self.ticks = observed_ticks if observed_ticks is not None else []

    def step(self, context):
        self.ticks.append(context.tick)

    def export_state(self):
        return {"ticks": list(self.ticks)}

    def import_state(self, state):
        if not isinstance(state, dict) or set(state) != {"ticks"}:
            raise ValueError("invalid user counter state")
        self.ticks = list(state["ticks"])


def _user_counter_registration(
    observed_ticks=None,
    *,
    active_from_tick=0,
    active_until_tick=None,
    created_processes=None,
):
    def create_process(context):
        process = _UserCounterProcess(observed_ticks)
        if created_processes is not None:
            created_processes.append(process)
        return process

    return ProcessFactoryRegistration(
        ProcessComponentSpec(
            "user-counter",
            "1",
            40,
            dependencies=("environmental-water-step",),
            active_from_tick=active_from_tick,
            active_until_tick=active_until_tick,
        ),
        create_process,
    )


def test_user_process_registration_is_applied_to_new_runs_and_manifest():
    observed_ticks = []
    simulation = TerrainEnvironmentSimulation()
    simulation.register_process(_user_counter_registration(observed_ticks))
    created = simulation.create_demo_run()
    state = simulation._states[created.run_id]
    assert [
        item.component_id
        for item in state.process_composition_plan.ordered_components()
    ] == [
        "environmental-water-step",
        "user-counter",
    ]

    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, 3)
    assert observed_ticks == [0, 1, 2]
    assert (
        simulation._runtime.run_manifest(created.run_id).source_config_fingerprint
        == state.process_composition_plan.fingerprint
    )


def test_user_process_registration_obeys_half_open_activation_window():
    observed_ticks = []
    simulation = TerrainEnvironmentSimulation()
    simulation.register_process(
        _user_counter_registration(
            observed_ticks,
            active_from_tick=2,
            active_until_tick=4,
        )
    )
    created = simulation.create_demo_run()
    simulation.start_run(created.run_id)

    simulation.advance_run(created.run_id, 6)

    assert observed_ticks == [2, 3]


def test_user_process_registration_checkpoint_restores_process_state():
    source_processes = []
    source = TerrainEnvironmentSimulation()
    source.register_process(
        _user_counter_registration(created_processes=source_processes)
    )
    created = source.create_demo_run()
    source.start_run(created.run_id)
    source.advance_run(created.run_id, 2)
    checkpoint = source.checkpoint_run(created.run_id)

    restored_processes = []
    restored = TerrainEnvironmentSimulation()
    restored.register_process(
        _user_counter_registration(created_processes=restored_processes)
    )
    restored_snapshot = restored.restore_checkpoint(checkpoint)
    restored.resume_run(restored_snapshot.run_id)
    restored.advance_run(restored_snapshot.run_id, 5)

    assert source_processes[0].ticks == [0, 1]
    assert restored_processes[0].ticks == [0, 1, 2, 3, 4]


def test_user_process_registration_does_not_mutate_existing_run_composition():
    simulation = TerrainEnvironmentSimulation()
    first = simulation.create_demo_run()
    first_plan = simulation._states[first.run_id].process_composition_plan

    simulation.register_process(_user_counter_registration())
    second = simulation.create_demo_run()

    assert [
        item.component_id
        for item in simulation._states[first.run_id].process_composition_plan.components
    ] == ["environmental-water-step"]
    second_plan = simulation._states[second.run_id].process_composition_plan
    assert [item.component_id for item in second_plan.ordered_components()] == [
        "environmental-water-step",
        "user-counter",
    ]
    assert first_plan.fingerprint != second_plan.fingerprint


def test_user_process_registration_rejects_duplicate_and_reserved_ids():
    simulation = TerrainEnvironmentSimulation()
    registration = _user_counter_registration()
    simulation.register_process(registration)
    with pytest.raises(ValueError, match="already registered"):
        simulation.register_process(registration)
    with pytest.raises(ValueError, match="reserved"):
        simulation.register_process(
            ProcessFactoryRegistration(
                ProcessComponentSpec("environmental-water-step", "1", 40),
                lambda context: _UserCounterProcess(),
            )
        )
