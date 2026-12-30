"""Tests for the decoded-raster canonical import boundary."""

import pytest

from social_dynamics_simulation.geography.importers.raster import (
    build_imported_raster_layer,
)
from social_dynamics_simulation.geography.provenance import GeographicSourceMetadata
from social_dynamics_simulation.geography.world import GridSpec


def _provenance(**overrides):
    values = {
        "source_id": "dem-tile-001",
        "provider": "Example provider",
        "dataset": "Example DEM",
        "product_version": "1.0",
        "source_reference": "https://example.invalid/dem",
        "licence_id": "CC-BY-4.0",
        "attribution": "Example attribution",
        "source_checksum_sha256": "c" * 64,
        "source_crs": "EPSG:32648",
        "source_extent": (500000.0, 1000000.0, 500020.0, 1000020.0),
        "source_resolution": (10.0, 10.0),
        "source_nodata_encoding": "-9999",
        "source_semantic": "elevation",
        "representation_kind": "dsm",
        "acquired_at": "2026-12-29T08:00:00+07:00",
        "vertical_reference_status": "known",
        "vertical_datum": "EGM2008",
    }
    values.update(overrides)
    return GeographicSourceMetadata(**values)


def test_import_boundary_builds_provenance_bearing_canonical_raster():
    grid = GridSpec(rows=2, columns=2, cell_size_m=10.0)
    provenance = _provenance()

    layer = build_imported_raster_layer(
        grid,
        layer_id="elevation-imported",
        semantic="elevation",
        unit="m",
        values=((100.0, 101.0), (102.0, None)),
        provenance=provenance,
    )

    assert layer.shape == (grid.rows, grid.columns)
    assert layer.values == ((100.0, 101.0), (102.0, None))
    assert layer.provenance == provenance


def test_import_boundary_rejects_grid_shape_mismatch():
    with pytest.raises(ValueError, match="shape must match"):
        build_imported_raster_layer(
            GridSpec(rows=2, columns=2, cell_size_m=10.0),
            layer_id="elevation-imported",
            semantic="elevation",
            unit="m",
            values=((100.0, 101.0, 102.0),),
            provenance=_provenance(),
        )


def test_import_boundary_rejects_semantic_mismatch():
    with pytest.raises(ValueError, match="semantic must match"):
        build_imported_raster_layer(
            GridSpec(rows=1, columns=1, cell_size_m=10.0),
            layer_id="temperature-imported",
            semantic="temperature",
            unit="degC",
            values=((20.0,),),
            provenance=_provenance(),
        )


@pytest.mark.parametrize(
    ("grid", "provenance", "message"),
    [
        ("not-a-grid", _provenance(), "grid must be a GridSpec"),
        (
            GridSpec(rows=1, columns=1, cell_size_m=10.0),
            "not-provenance",
            "provenance must be GeographicSourceMetadata",
        ),
    ],
)
def test_import_boundary_rejects_untyped_contract_inputs(grid, provenance, message):
    with pytest.raises(TypeError, match=message):
        build_imported_raster_layer(
            grid,
            layer_id="elevation-imported",
            semantic="elevation",
            unit="m",
            values=((100.0,),),
            provenance=provenance,
        )
