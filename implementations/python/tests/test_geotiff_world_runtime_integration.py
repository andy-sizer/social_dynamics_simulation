"""End-to-end test from a GeoTIFF DEM import into a live SDS world run."""

from __future__ import annotations

import math

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import transform_bounds

from social_dynamics_simulation.application.terrain_environment_simulation import (
    TerrainEnvironmentSimulation,
)
from social_dynamics_simulation.environment.processes.step import (
    EnvironmentalProcessConfig,
)
from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.environment.storms.scheduler_events import (
    StormLifecycleEvent,
)
from social_dynamics_simulation.geography.importers.geotiff import (
    calculate_file_sha256,
    read_geotiff_raster_layer,
)
from social_dynamics_simulation.geography.provenance import GeographicSourceMetadata
from social_dynamics_simulation.geography.world import GridSpec, World, RasterLayer


def _environment_for(world: World) -> EnvironmentalState:
    mask = world.elevation.values

    def layer(layer_id: str, semantic: str, unit: str, value: float) -> RasterLayer:
        return RasterLayer(
            layer_id,
            semantic,
            unit,
            tuple(
                tuple(None if cell is None else value for cell in row) for row in mask
            ),
        )

    return EnvironmentalState(
        temperature_c=layer("temperature", "temperature", "degC", 20.0),
        soil_moisture_mm=layer("soil_moisture", "soil_moisture", "mm", 0.0),
        surface_water_mm=layer("surface_water", "surface_water", "mm", 0.0),
    )


def test_geotiff_dem_import_runs_as_provenance_bearing_world(tmp_path):
    source_path = tmp_path / "synthetic-dem.tif"
    source_transform = from_origin(108.0, 17.0, 1 / 3600, 1 / 3600)
    source_values = np.array(
        [
            [120.0, 121.0, 122.0, 123.0],
            [119.0, -9999.0, 121.0, 122.0],
            [118.0, 119.0, 120.0, 121.0],
            [117.0, 118.0, 119.0, 120.0],
        ],
        dtype=np.float32,
    )

    with rasterio.open(
        source_path,
        "w",
        driver="GTiff",
        height=source_values.shape[0],
        width=source_values.shape[1],
        count=1,
        dtype="float32",
        crs="EPSG:4326",
        transform=source_transform,
        nodata=-9999.0,
    ) as dataset:
        dataset.write(source_values, 1)
        bounds = dataset.bounds
        resolution = dataset.res
        source_extent = (bounds.left, bounds.bottom, bounds.right, bounds.top)

    projected = transform_bounds(
        "EPSG:4326", "EPSG:32649", *source_extent, densify_pts=21
    )
    left, bottom, right, top = projected
    cell_size_m = 30.0
    origin_x = math.floor(left / cell_size_m) * cell_size_m
    origin_y = math.floor(bottom / cell_size_m) * cell_size_m
    columns = math.ceil((right - origin_x) / cell_size_m)
    rows = math.ceil((top - origin_y) / cell_size_m)
    grid = GridSpec(rows, columns, cell_size_m, origin_x, origin_y, crs="EPSG:32649")
    provenance = GeographicSourceMetadata(
        source_id="synthetic-dem-runtime-integration",
        provider="SDS integration test",
        dataset="synthetic GeoTIFF elevation",
        product_version="test-v1",
        source_reference="synthetic test fixture",
        licence_id="test-only",
        attribution="Synthetic data; no external source",
        source_checksum_sha256=calculate_file_sha256(source_path),
        source_crs="EPSG:4326",
        source_extent=source_extent,
        source_resolution=resolution,
        source_nodata_encoding="GeoTIFF nodata=-9999",
        source_semantic="elevation",
        representation_kind="digital_surface_model",
        acquired_at="2027-01-02T00:00:00Z",
        vertical_reference_status="known",
        vertical_datum="EGM2008 (EPSG:3855)",
    )
    elevation = read_geotiff_raster_layer(
        source_path,
        grid,
        target_crs="EPSG:32649",
        layer_id="elevation",
        semantic="elevation",
        unit="m",
        provenance=provenance,
        resampling="nearest",
    )
    world = World("imported-geotiff-world", grid, elevation, ())
    expected_provenance = elevation.provenance

    assert expected_provenance is not None
    assert world.elevation.provenance is not None
    assert (
        world.elevation.provenance.source_checksum_sha256
        == provenance.source_checksum_sha256
    )
    assert world.elevation.provenance.transformations[-1].operation == (
        "reproject_and_resample"
    )
    assert any(value is None for row in elevation.values for value in row)
    assert any(value is not None for row in elevation.values for value in row)

    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_world_run(
        world,
        _environment_for(world),
        StormState(
            "imported-terrain-smoke",
            centre_row=(rows - 1) / 2,
            centre_column=(columns - 1) / 2,
            radius_cells=2.0,
            peak_rainfall_mm_per_tick=1.0,
        ),
        EnvironmentalProcessConfig(0.5, 2.0, 5.0),
        (
            StormLifecycleEvent(0, "start"),
            StormLifecycleEvent(6, "end"),
        ),
    )
    simulation.start_run(created.run_id)
    _, observed = simulation.advance_run(created.run_id, 1)

    observed_rasters = {item.layer_id: item for item in observed.environment.rasters}
    assert observed_rasters["elevation"].values == elevation.values
    assert (
        simulation._states[created.run_id].world.elevation.provenance
        == expected_provenance
    )
    assert observed.run.tick == 1

    checkpoint = simulation.checkpoint_run(created.run_id)
    restored_simulation = TerrainEnvironmentSimulation()
    restored = restored_simulation.restore_checkpoint(checkpoint)
    assert (
        restored_simulation._states[restored.run_id].world.elevation.provenance
        == expected_provenance
    )
