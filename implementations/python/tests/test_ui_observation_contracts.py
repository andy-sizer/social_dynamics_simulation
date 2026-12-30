"""Contract tests for versioned UI observation DTOs."""

import json

import pytest

from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.geography.world import RasterLayer, build_demo_world
from social_dynamics_simulation.ui.ui_observation_contracts import (
    EnvironmentSnapshot,
    EventObservation,
    LayerDescriptor,
    ProcessObservation,
    RasterObservation,
    WorldDescriptor,
    build_environment_snapshot,
    build_selected_cell_inspection,
    environment_snapshot_payload,
    event_observation_payload,
    process_observation_payload,
    selected_cell_inspection_payload,
)


def make_environment():
    world = build_demo_world()
    shape = (world.grid.rows, world.grid.columns)
    state = EnvironmentalState(
        temperature_c=RasterLayer(
            "temperature",
            "temperature",
            "degC",
            tuple(tuple(18.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
        soil_moisture_mm=RasterLayer(
            "soil_moisture",
            "soil_moisture",
            "mm",
            tuple(tuple(2.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
        surface_water_mm=RasterLayer(
            "surface_water",
            "surface_water",
            "mm",
            tuple(tuple(0.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
    )
    return world, state


def test_snapshot_contains_versioned_layers_and_same_authoritative_tick():
    world, state = make_environment()

    snapshot = build_environment_snapshot("run-001", 7, world, state)

    assert snapshot.schema_version == "sds-environment-snapshot-v1"
    assert snapshot.world.schema_version == "sds-world-descriptor-v1"
    assert snapshot.world.world_id == world.world_id
    assert {raster.layer_id for raster in snapshot.rasters} == {
        "elevation",
        "temperature",
        "soil_moisture",
        "surface_water",
    }
    assert all(raster.tick == 7 for raster in snapshot.rasters)
    assert all(raster.run_id == "run-001" for raster in snapshot.rasters)
    assert snapshot.world.features[0].feature_id == "river-main"


def test_snapshot_preserves_explicit_no_data_values():
    world, state = make_environment()
    temperature = state.temperature_c
    rows = [list(row) for row in temperature.values]
    rows[0][0] = None
    state = EnvironmentalState(
        temperature_c=RasterLayer(
            temperature.layer_id,
            temperature.semantic,
            temperature.unit,
            tuple(tuple(row) for row in rows),
        ),
        soil_moisture_mm=state.soil_moisture_mm,
        surface_water_mm=state.surface_water_mm,
    )

    snapshot = build_environment_snapshot("run-002", 0, world, state)

    observed = next(r for r in snapshot.rasters if r.layer_id == "temperature")
    assert observed.values[0][0] is None


def test_raster_observation_rejects_invalid_values_and_shapes():
    with pytest.raises(ValueError, match="finite numbers or null"):
        RasterObservation(
            "sds-raster-observation-v1",
            "run",
            "world",
            "rain",
            "rainfall",
            "mm",
            0,
            1,
            1,
            ((float("nan"),),),
        )
    with pytest.raises(ValueError, match="column count"):
        RasterObservation(
            "sds-raster-observation-v1",
            "run",
            "world",
            "rain",
            "rainfall",
            "mm",
            0,
            1,
            2,
            ((1.0,),),
        )


def test_snapshot_rejects_mixed_ticks_and_duplicate_layer_ids():
    world, state = make_environment()
    snapshot = build_environment_snapshot("run-003", 4, world, state)
    first = snapshot.rasters[0]
    changed = RasterObservation(
        first.schema_version,
        first.run_id,
        first.world_id,
        first.layer_id,
        first.semantic,
        first.unit,
        5,
        first.rows,
        first.columns,
        first.values,
    )
    with pytest.raises(ValueError, match="identity, dimensions or tick mismatch"):
        EnvironmentSnapshot(
            snapshot.schema_version,
            snapshot.run_id,
            snapshot.tick,
            snapshot.world,
            (changed, *snapshot.rasters[1:]),
        )
    with pytest.raises(ValueError, match="layer IDs must be unique"):
        EnvironmentSnapshot(
            snapshot.schema_version,
            snapshot.run_id,
            snapshot.tick,
            snapshot.world,
            (first, first),
        )


def test_snapshot_rejects_empty_run_id_and_negative_tick():
    world, state = make_environment()
    with pytest.raises(ValueError, match="run_id"):
        build_environment_snapshot(" ", 0, world, state)
    with pytest.raises(ValueError, match="tick"):
        build_environment_snapshot("run", -1, world, state)


def test_world_descriptor_rejects_nonfinite_origin_and_mismatched_layer_shape():
    with pytest.raises(ValueError, match="origin_x_m"):
        WorldDescriptor(
            "sds-world-descriptor-v1",
            "world",
            2,
            2,
            10.0,
            float("nan"),
            0.0,
            "m",
            (),
            (),
        )
    with pytest.raises(ValueError, match="layer dimensions"):
        WorldDescriptor(
            "sds-world-descriptor-v1",
            "world",
            2,
            2,
            10.0,
            0.0,
            0.0,
            "m",
            (LayerDescriptor("elevation", "elevation", "m", 1, 2),),
            (),
        )


def test_selected_cell_inspection_reports_coordinates_layers_and_features():
    world, state = make_environment()
    temperature = state.temperature_c
    temperature_rows = [list(values) for values in temperature.values]
    temperature_rows[1][3] = None
    state = EnvironmentalState(
        temperature_c=RasterLayer(
            temperature.layer_id,
            temperature.semantic,
            temperature.unit,
            tuple(tuple(values) for values in temperature_rows),
        ),
        soil_moisture_mm=state.soil_moisture_mm,
        surface_water_mm=state.surface_water_mm,
    )
    snapshot = build_environment_snapshot("run-cell", 9, world, state)

    inspection = build_selected_cell_inspection(snapshot, 1, 3)

    assert inspection.schema_version == "sds-selected-cell-v1"
    assert (inspection.run_id, inspection.world_id, inspection.tick) == (
        "run-cell",
        world.world_id,
        9,
    )
    assert (inspection.row, inspection.column) == (1, 3)
    assert (inspection.centre_x_m, inspection.centre_y_m) == (350.0, 150.0)
    readings = {reading.layer_id: reading for reading in inspection.readings}
    assert readings["elevation"].unit == "m"
    assert readings["temperature"].value is None
    assert readings["soil_moisture"].value == 2.0
    assert inspection.feature_ids == ("lake-north",)


def test_selected_cell_inspection_rejects_out_of_bounds_and_non_integer_indices():
    world, state = make_environment()
    snapshot = build_environment_snapshot("run-cell", 0, world, state)

    with pytest.raises(IndexError, match="outside"):
        build_selected_cell_inspection(snapshot, world.grid.rows, 0)
    with pytest.raises(ValueError, match="integers"):
        build_selected_cell_inspection(snapshot, True, 0)


def test_environment_snapshot_payload_is_json_compatible_and_preserves_no_data():
    world, state = make_environment()
    temperature = state.temperature_c
    rows = [list(values) for values in temperature.values]
    rows[0][0] = None
    state = EnvironmentalState(
        temperature_c=RasterLayer(
            temperature.layer_id,
            temperature.semantic,
            temperature.unit,
            tuple(tuple(values) for values in rows),
        ),
        soil_moisture_mm=state.soil_moisture_mm,
        surface_water_mm=state.surface_water_mm,
    )
    snapshot = build_environment_snapshot("run-json", 3, world, state)

    encoded = json.dumps(environment_snapshot_payload(snapshot), allow_nan=False)
    payload = json.loads(encoded)

    assert payload["schema_version"] == "sds-environment-snapshot-v1"
    assert payload["tick"] == 3
    temperature_payload = next(
        layer for layer in payload["rasters"] if layer["layer_id"] == "temperature"
    )
    assert temperature_payload["values"][0][0] is None
    assert temperature_payload["unit"] == "degC"


def test_selected_cell_payload_is_json_compatible():
    world, state = make_environment()
    snapshot = build_environment_snapshot("run-json", 4, world, state)
    inspection = build_selected_cell_inspection(snapshot, 1, 3)

    payload = json.loads(
        json.dumps(selected_cell_inspection_payload(inspection), allow_nan=False)
    )

    assert payload["schema_version"] == "sds-selected-cell-v1"
    assert payload["run_id"] == "run-json"
    assert payload["row"] == 1
    assert payload["column"] == 3
    assert payload["readings"][0]["unit"] == "m"


def test_event_observation_is_versioned_and_json_serializable():
    observation = EventObservation(
        schema_version="sds-event-observation-v1",
        event_id="storm-start-1",
        run_id="run-events",
        tick=5,
        event_type="storm_started",
        label="Storm begins",
        source_subsystem="storm_model",
        data_schema_version="sds-storm-start-v1",
        data_json='{"storm_id":"storm-1","intensity_mm_per_tick":4.0}',
        related_feature_ids=("river-main",),
        related_layer_ids=("rainfall",),
    )

    payload = json.loads(json.dumps(event_observation_payload(observation)))

    assert payload["schema_version"] == "sds-event-observation-v1"
    assert payload["tick"] == 5
    assert payload["related_feature_ids"] == ["river-main"]
    assert json.loads(payload["data_json"])["storm_id"] == "storm-1"


def test_event_observation_rejects_invalid_data_and_duplicate_related_ids():
    with pytest.raises(ValueError, match="finite JSON object"):
        EventObservation(
            "sds-event-observation-v1",
            "event-1",
            "run",
            0,
            "storm_started",
            "Storm begins",
            "storm_model",
            "storm-start-v1",
            '{"intensity":NaN}',
        )
    with pytest.raises(ValueError, match="must be unique"):
        EventObservation(
            "sds-event-observation-v1",
            "event-2",
            "run",
            0,
            "storm_started",
            "Storm begins",
            "storm_model",
            "storm-start-v1",
            "{}",
            ("river-main", "river-main"),
        )


def test_process_observation_is_versioned_and_json_serializable():
    observation = ProcessObservation(
        schema_version="sds-process-observation-v1",
        run_id="run-process",
        tick=6,
        process_id="environment-water-step",
        process_name="Environmental water step",
        protocol_version="water-step-v1",
        label="Rainfall and infiltration updated",
        diagnostics_json='{"rainfall_input_mm":12.0,"water_balance_error_mm":0.0}',
    )

    payload = json.loads(json.dumps(process_observation_payload(observation)))

    assert payload["schema_version"] == "sds-process-observation-v1"
    assert payload["tick"] == 6
    assert json.loads(payload["diagnostics_json"])["water_balance_error_mm"] == 0.0


def test_process_observation_rejects_non_object_diagnostics():
    with pytest.raises(ValueError, match="finite JSON object"):
        ProcessObservation(
            "sds-process-observation-v1",
            "run",
            0,
            "water-step",
            "Water step",
            "water-step-v1",
            "Water updated",
            "[]",
        )
