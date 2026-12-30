"""Tests for the Rasterio-backed canonical GeoTIFF reader."""

# ruff: noqa: I001

import dataclasses
import hashlib
import math

import numpy as np
import pytest
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import array_bounds, from_origin
from rasterio.warp import transform_bounds

from social_dynamics_simulation.geography.provenance import GeographicSourceMetadata
from social_dynamics_simulation.geography.importers.geotiff import (
    calculate_file_sha256,
    read_geotiff_raster_layer,
)
from social_dynamics_simulation.geography.world import GridSpec


def _source_metadata(dataset, *, source_crs="EPSG:4326"):
    bounds = array_bounds(dataset.height, dataset.width, dataset.transform)
    return GeographicSourceMetadata(
        source_id="geotiff-reader-fixture",
        provider="SDS test fixture",
        dataset="synthetic Copernicus-shaped GLO-30 GeoTIFF",
        product_version="test-fixture-v1",
        source_reference="in-memory GeoTIFF fixture",
        licence_id="test-only",
        attribution="not a real Copernicus data extract",
        source_checksum_sha256="0" * 64,
        source_crs=source_crs,
        source_extent=(bounds[0], bounds[1], bounds[2], bounds[3]),
        source_resolution=dataset.res,
        source_nodata_encoding="GeoTIFF nodata=-9999",
        source_semantic="elevation",
        representation_kind="digital_surface_model",
        acquired_at="2026-12-29T00:00:00Z",
        vertical_reference_status="known",
        vertical_datum="EGM2008 (EPSG:3855)",
    )


def _verified_provenance(source_path, provenance):
    checksum = calculate_file_sha256(source_path)
    return dataclasses.replace(provenance, source_checksum_sha256=checksum)


def _target_grid(transform, width, height):
    source_bounds = array_bounds(height, width, transform)
    projected = transform_bounds(
        "EPSG:4326",
        "EPSG:32649",
        *source_bounds,
        densify_pts=21,
    )
    left, bottom, right, top = projected
    cell_size_m = 30.0
    origin_x = math.floor(left / cell_size_m) * cell_size_m
    origin_y = math.floor(bottom / cell_size_m) * cell_size_m
    columns = math.ceil((right - origin_x) / cell_size_m)
    rows = math.ceil((top - origin_y) / cell_size_m)
    return GridSpec(rows, columns, cell_size_m, origin_x, origin_y)


def test_reader_reprojects_resamples_and_preserves_nodata_and_vertical_datum(tmp_path):
    transform = from_origin(108.0, 17.0, 1 / 3600, 1 / 3600)
    values = np.array(
        [
            [10.0, 10.0, 10.0, 10.0],
            [20.0, -9999.0, 20.0, 20.0],
            [30.0, 30.0, 30.0, 30.0],
            [40.0, 40.0, 40.0, 40.0],
        ],
        dtype=np.float32,
    )
    with MemoryFile() as memory_file:
        with memory_file.open(
            driver="GTiff",
            height=values.shape[0],
            width=values.shape[1],
            count=1,
            dtype="float32",
            crs="EPSG:4326",
            transform=transform,
            nodata=-9999.0,
        ) as dataset:
            dataset.write(values, 1)
            provenance = _source_metadata(dataset)

        source_path = tmp_path / "source.tif"
        source_path.write_bytes(bytes(memory_file.getbuffer()))
        provenance = _verified_provenance(source_path, provenance)
        grid = _target_grid(transform, values.shape[1], values.shape[0])
        layer = read_geotiff_raster_layer(
            source_path,
            grid,
            target_crs="EPSG:32649",
            layer_id="copdem-elevation-test",
            semantic="elevation",
            unit="m",
            provenance=provenance,
            resampling="nearest",
        )

    assert layer.shape == (grid.rows, grid.columns)
    assert layer.provenance is not None
    assert layer.provenance.vertical_datum == "EGM2008 (EPSG:3855)"
    assert layer.provenance.transformations[-1].operation == "reproject_and_resample"
    parameters = dict(layer.provenance.transformations[-1].parameters)
    assert parameters["target_crs"] == "EPSG:32649"
    assert parameters["row_order"] == "south_to_north"
    valid_rows = [
        row for row in layer.values if any(value is not None for value in row)
    ]
    assert valid_rows
    assert any(value is None for row in layer.values for value in row)
    assert sum(value for value in valid_rows[0] if value is not None) > sum(
        value for value in valid_rows[-1] if value is not None
    )


def test_reader_rejects_geographic_target_crs(tmp_path):
    transform = from_origin(108.0, 17.0, 1 / 3600, 1 / 3600)
    with MemoryFile() as memory_file:
        with memory_file.open(
            driver="GTiff",
            height=2,
            width=2,
            count=1,
            dtype="float32",
            crs="EPSG:4326",
            transform=transform,
            nodata=-9999.0,
        ) as dataset:
            dataset.write(np.ones((2, 2), dtype=np.float32), 1)
            provenance = _source_metadata(dataset)

        source_path = tmp_path / "source.tif"
        source_path.write_bytes(bytes(memory_file.getbuffer()))
        provenance = _verified_provenance(source_path, provenance)
        with pytest.raises(ValueError, match="projected CRS"):
            read_geotiff_raster_layer(
                source_path,
                GridSpec(2, 2, 30.0),
                target_crs="EPSG:4326",
                layer_id="elevation",
                semantic="elevation",
                unit="m",
                provenance=provenance,
            )


def test_reader_rejects_provenance_crs_mismatch(tmp_path):
    transform = from_origin(108.0, 17.0, 1 / 3600, 1 / 3600)
    with MemoryFile() as memory_file:
        with memory_file.open(
            driver="GTiff",
            height=2,
            width=2,
            count=1,
            dtype="float32",
            crs="EPSG:4326",
            transform=transform,
            nodata=-9999.0,
        ) as dataset:
            dataset.write(np.ones((2, 2), dtype=np.float32), 1)
            provenance = _source_metadata(dataset, source_crs="EPSG:32649")

        source_path = tmp_path / "source.tif"
        source_path.write_bytes(bytes(memory_file.getbuffer()))
        provenance = _verified_provenance(source_path, provenance)
        with pytest.raises(ValueError, match="source_crs"):
            read_geotiff_raster_layer(
                source_path,
                GridSpec(2, 2, 30.0),
                target_crs="EPSG:32649",
                layer_id="elevation",
                semantic="elevation",
                unit="m",
                provenance=provenance,
            )


def test_reader_rejects_conflicting_nodata_override(tmp_path):
    transform = from_origin(108.0, 17.0, 1 / 3600, 1 / 3600)
    with MemoryFile() as memory_file:
        with memory_file.open(
            driver="GTiff",
            height=2,
            width=2,
            count=1,
            dtype="float32",
            crs="EPSG:4326",
            transform=transform,
            nodata=-9999.0,
        ) as dataset:
            dataset.write(np.ones((2, 2), dtype=np.float32), 1)
            provenance = _source_metadata(dataset)

        source_path = tmp_path / "source.tif"
        source_path.write_bytes(bytes(memory_file.getbuffer()))
        provenance = _verified_provenance(source_path, provenance)
        with pytest.raises(ValueError, match="conflicts"):
            read_geotiff_raster_layer(
                source_path,
                GridSpec(2, 2, 30.0),
                target_crs="EPSG:32649",
                layer_id="elevation",
                semantic="elevation",
                unit="m",
                provenance=provenance,
                source_nodata_value=-32767.0,
            )


def test_reader_rejects_missing_band(tmp_path):
    transform = from_origin(108.0, 17.0, 1 / 3600, 1 / 3600)
    with MemoryFile() as memory_file:
        with memory_file.open(
            driver="GTiff",
            height=2,
            width=2,
            count=1,
            dtype="float32",
            crs="EPSG:4326",
            transform=transform,
            nodata=-9999.0,
        ) as dataset:
            dataset.write(np.ones((2, 2), dtype=np.float32), 1)
            provenance = _source_metadata(dataset)

        source_path = tmp_path / "source.tif"
        source_path.write_bytes(bytes(memory_file.getbuffer()))
        provenance = _verified_provenance(source_path, provenance)
        with pytest.raises(ValueError, match="band"):
            read_geotiff_raster_layer(
                source_path,
                GridSpec(2, 2, 30.0),
                target_crs="EPSG:32649",
                layer_id="elevation",
                semantic="elevation",
                unit="m",
                provenance=provenance,
                band=2,
            )


def test_calculate_file_sha256_streams_file_contents(tmp_path):
    source = tmp_path / "source.tif"
    source.write_bytes(b"Copernicus sample bytes")
    assert (
        calculate_file_sha256(source)
        == hashlib.sha256(b"Copernicus sample bytes").hexdigest()
    )


def test_reader_rejects_source_checksum_mismatch(tmp_path):
    transform = from_origin(108.0, 17.0, 1 / 3600, 1 / 3600)
    source_path = tmp_path / "source.tif"
    with rasterio.open(
        source_path,
        "w",
        driver="GTiff",
        height=2,
        width=2,
        count=1,
        dtype="float32",
        crs="EPSG:4326",
        transform=transform,
        nodata=-9999.0,
    ) as dataset:
        dataset.write(np.ones((2, 2), dtype=np.float32), 1)
        provenance = _source_metadata(dataset)

    with pytest.raises(ValueError, match="SHA-256"):
        read_geotiff_raster_layer(
            source_path,
            GridSpec(2, 2, 30.0),
            target_crs="EPSG:32649",
            layer_id="elevation",
            semantic="elevation",
            unit="m",
            provenance=provenance,
        )
