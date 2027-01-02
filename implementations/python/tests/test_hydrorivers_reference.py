# ruff: noqa: I001
"""Tests for the HydroRIVERS-to-SDS canonical grid adapter."""

import pytest

from social_dynamics_simulation.data.hydrorivers.reference import (
    HydroRiversReach,
    compare_hydrorivers_with_d8_candidates,
    map_hydrorivers_reaches_to_grid,
)
from social_dynamics_simulation.geography.provenance import GeographicSourceMetadata
from social_dynamics_simulation.geography.world import GridSpec


pytestmark = pytest.mark.fast


def provenance(**overrides):
    values = {
        "source_id": "hydrorivers-v10-as",
        "provider": "HydroSHEDS",
        "dataset": "HydroRIVERS",
        "product_version": "1.0",
        "source_reference": "https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_as_shp.zip",
        "licence_id": "HydroSHEDS product-specific licence agreement",
        "attribution": "Lehner and Grill (2013), HydroRIVERS",
        "source_checksum_sha256": "a" * 64,
        "source_crs": "EPSG:4326",
        "source_extent": (108.0, 16.0, 109.0, 17.0),
        "source_resolution": (15.0 / 3600.0, 15.0 / 3600.0),
        "source_nodata_encoding": "not_applicable",
        "source_semantic": "river_network",
        "representation_kind": "vector_line_network",
        "acquired_at": "2026-12-29T12:00:00+00:00",
        "vertical_reference_status": "not_applicable",
    }
    values.update(overrides)
    return GeographicSourceMetadata(**values)


def reach(reach_id="100", coordinates=((5.0, 5.0), (95.0, 95.0)), **overrides):
    values = {
        "reach_id": reach_id,
        "downstream_reach_id": None,
        "main_river_id": reach_id,
        "coordinates_m": coordinates,
        "length_km": 1.0,
        "catchment_area_km2": 12.0,
        "upstream_area_km2": 30.0,
        "average_discharge_m3_s": 0.5,
        "strahler_order": 2,
        "endorheic": False,
    }
    values.update(overrides)
    return HydroRiversReach(**values)


def test_reach_line_maps_to_ordered_canonical_grid_cells():
    grid = GridSpec(rows=10, columns=10, cell_size_m=10.0)
    imported = map_hydrorivers_reaches_to_grid((reach(),), grid, provenance())

    mapped = imported.reaches[0]
    assert mapped.reach_id == "100"
    assert mapped.feature.feature_type == "river_reach"
    assert mapped.feature.cells[0] == (0, 0)
    assert mapped.feature.cells[-1] == (9, 9)
    assert all(
        max(
            abs(first[0] - second[0]),
            abs(first[1] - second[1]),
        )
        <= 1
        for first, second in zip(
            mapped.feature.cells, mapped.feature.cells[1:], strict=False
        )
    )
    assert imported.reference_cells == frozenset(mapped.feature.cells)


def test_local_line_coordinates_respect_nonzero_grid_origin():
    grid = GridSpec(
        rows=10,
        columns=10,
        cell_size_m=10.0,
        origin_x_m=500000.0,
        origin_y_m=1800000.0,
    )
    imported = map_hydrorivers_reaches_to_grid(
        (reach(coordinates=((5.0, 5.0), (95.0, 95.0))),),
        grid,
        provenance(),
    )

    assert imported.reaches[0].feature.cells[0] == (0, 0)
    assert imported.reaches[0].feature.cells[-1] == (9, 9)


def test_outside_reaches_are_reported_without_fabricating_cells():
    imported = map_hydrorivers_reaches_to_grid(
        (reach(coordinates=((200.0, 200.0), (300.0, 300.0))),),
        GridSpec(rows=10, columns=10, cell_size_m=10.0),
        provenance(),
    )

    assert imported.reaches == ()
    assert imported.omitted_reach_ids == ("100",)


def test_downstream_reference_id_and_attributes_are_preserved():
    imported = map_hydrorivers_reaches_to_grid(
        (
            reach(
                downstream_reach_id="200",
                main_river_id="900",
                catchment_area_km2=5.5,
                upstream_area_km2=80.0,
                average_discharge_m3_s=2.25,
                strahler_order=3,
                endorheic=True,
            ),
        ),
        GridSpec(rows=10, columns=10, cell_size_m=10.0),
        provenance(),
    )

    mapped = imported.reaches[0]
    assert mapped.downstream_reach_id == "200"
    assert mapped.main_river_id == "900"
    assert mapped.catchment_area_km2 == 5.5
    assert mapped.upstream_area_km2 == 80.0
    assert mapped.average_discharge_m3_s == 2.25
    assert mapped.strahler_order == 3
    assert mapped.endorheic is True


def test_import_rejects_duplicate_ids_and_wrong_provenance_semantics():
    grid = GridSpec(rows=10, columns=10, cell_size_m=10.0)
    with pytest.raises(ValueError, match="unique"):
        map_hydrorivers_reaches_to_grid((reach(), reach()), grid, provenance())
    with pytest.raises(ValueError, match="river_network"):
        map_hydrorivers_reaches_to_grid(
            (reach(),),
            grid,
            provenance(source_semantic="elevation"),
        )


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("length_km", -1.0, "non-negative"),
        ("average_discharge_m3_s", float("nan"), "non-negative"),
        ("strahler_order", -1, "non-negative integer"),
        ("endorheic", 1, "boolean"),
        ("coordinates_m", ((0.0, 0.0),), "at least two points"),
    ],
)
def test_reach_rejects_invalid_source_attributes(field, value, message):
    with pytest.raises(ValueError, match=message):
        reach(**{field: value})


def test_spatial_comparison_is_symmetric_and_uses_metric_tolerance():
    grid = GridSpec(rows=10, columns=10, cell_size_m=10.0)
    result = compare_hydrorivers_with_d8_candidates(
        frozenset({(2, 2), (2, 3), (2, 4)}),
        frozenset({(2, 3), (2, 4), (3, 4), (8, 8)}),
        grid,
        tolerance_m=10.0,
    )

    assert result.reference_cell_count == 3
    assert result.d8_candidate_cell_count == 4
    assert result.matched_reference_cell_count == 3
    assert result.matched_d8_candidate_cell_count == 3
    assert result.reference_coverage_fraction == pytest.approx(1.0)
    assert result.d8_candidate_coverage_fraction == pytest.approx(0.75)


@pytest.mark.parametrize("cells", [{(0, 0)}, {(10, 0)}])
def test_spatial_comparison_requires_frozensets_and_in_grid_cells(cells):
    grid = GridSpec(rows=10, columns=10, cell_size_m=10.0)
    with pytest.raises(TypeError):
        compare_hydrorivers_with_d8_candidates(
            cells, frozenset(), grid, tolerance_m=10.0
        )
    with pytest.raises(ValueError, match="inside"):
        compare_hydrorivers_with_d8_candidates(
            frozenset({(10, 0)}), frozenset(), grid, tolerance_m=10.0
        )


def test_spatial_comparison_handles_empty_sets_and_validates_tolerance():
    grid = GridSpec(rows=2, columns=2, cell_size_m=10.0)
    empty = compare_hydrorivers_with_d8_candidates(
        frozenset(), frozenset(), grid, tolerance_m=0.0
    )
    assert empty.reference_coverage_fraction == 0.0
    assert empty.d8_candidate_coverage_fraction == 0.0
    with pytest.raises(ValueError, match="tolerance_m"):
        compare_hydrorivers_with_d8_candidates(
            frozenset(), frozenset(), grid, tolerance_m=-1.0
        )
