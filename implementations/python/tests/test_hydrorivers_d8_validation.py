"""Tests for scale-aware D8 contributing-area diagnostics."""

import pytest

from social_dynamics_simulation.geography.world import GridSpec, RasterLayer
from social_dynamics_simulation.geography.hydrology.d8_validation import (
    derive_d8_channel_candidates,
    derive_d8_downstream_cells,
)


def test_contributing_area_accumulates_tributaries_once():
    grid = GridSpec(rows=3, columns=3, cell_size_m=1000.0)
    downstream = (
        ((1, 1), None, (1, 1)),
        (None, (2, 1), None),
        (None, None, None),
    )
    valid = frozenset({(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 1)})

    result = derive_d8_channel_candidates(
        downstream, valid, grid, minimum_contributing_area_km2=3.0
    )

    assert result.contributing_area_km2[1][1] == pytest.approx(3.0)
    assert result.contributing_area_km2[2][1] == pytest.approx(4.0)
    assert result.contributing_area_km2[0][1] == pytest.approx(1.0)
    assert result.channel_candidate_cells == frozenset({(1, 1), (2, 1)})
    assert result.valid_cell_count == 7


def test_contributing_area_preserves_no_data_and_separate_components():
    grid = GridSpec(rows=1, columns=4, cell_size_m=1000.0)
    downstream = ((None, None, (0, 3), None),)
    valid = frozenset({(0, 0), (0, 2), (0, 3)})

    result = derive_d8_channel_candidates(
        downstream, valid, grid, minimum_contributing_area_km2=2.0
    )

    assert result.contributing_area_km2 == ((1.0, None, 1.0, 2.0),)
    assert result.channel_candidate_cells == frozenset({(0, 3)})


def test_contributing_area_rejects_cycles_and_links_into_no_data():
    grid = GridSpec(rows=1, columns=3, cell_size_m=100.0)
    with pytest.raises(ValueError, match="acyclic"):
        derive_d8_channel_candidates(
            (((0, 1), (0, 0), None),),
            frozenset({(0, 0), (0, 1), (0, 2)}),
            grid,
            minimum_contributing_area_km2=0.01,
        )
    with pytest.raises(ValueError, match="valid in-grid"):
        derive_d8_channel_candidates(
            (((0, 1), None, None),),
            frozenset({(0, 0), (0, 2)}),
            grid,
            minimum_contributing_area_km2=0.01,
        )


def test_contributing_area_validates_grid_and_threshold():
    grid = GridSpec(rows=1, columns=2, cell_size_m=100.0)
    with pytest.raises(ValueError, match="dimensions"):
        derive_d8_channel_candidates(
            ((None,),),
            frozenset({(0, 0)}),
            grid,
            minimum_contributing_area_km2=0.01,
        )
    with pytest.raises(ValueError, match="positive"):
        derive_d8_channel_candidates(
            ((None, None),),
            frozenset({(0, 0), (0, 1)}),
            grid,
            minimum_contributing_area_km2=0.0,
        )


def test_d8_links_follow_steepest_lower_neighbour_and_respect_boundaries():
    grid = GridSpec(rows=3, columns=3, cell_size_m=10.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        ((19.0, 18.0, 18.0), (19.0, 20.0, 18.0), (18.0, 17.0, 0.0)),
    )

    downstream = derive_d8_downstream_cells(elevation, grid)

    assert downstream[1][1] == (2, 2)
    assert downstream[0][0] is None
    assert downstream[2][2] is None


def test_d8_link_derivation_preserves_nodata_barriers():
    grid = GridSpec(rows=3, columns=3, cell_size_m=10.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        ((None, 9.0, 9.0), (9.0, 10.0, 9.0), (9.0, 9.0, 0.0)),
    )

    downstream = derive_d8_downstream_cells(elevation, grid)

    assert downstream[1][1] == (2, 2)
    assert downstream[0][0] is None
