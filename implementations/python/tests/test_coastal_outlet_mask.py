"""Tests for deriving explicit outlets from independent ocean masks."""

# ruff: noqa: I001

import pytest

from social_dynamics_simulation.geography.hydrology.coastal_outlets import (
    derive_ocean_adjacent_outlet_cells,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer


def test_derives_only_valid_land_side_cells_adjacent_to_ocean():
    grid = GridSpec(rows=4, columns=5, cell_size_m=500.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (4.0, 4.0, 4.0, 4.0, 4.0),
            (3.0, 3.0, 3.0, 3.0, 3.0),
            (2.0, 2.0, 2.0, 2.0, 2.0),
            (1.0, 1.0, 1.0, 1.0, 1.0),
        ),
    )
    ocean = (
        (True, True, False, False, False),
        (True, False, False, False, False),
        (False, False, False, False, False),
        (False, False, False, False, False),
    )

    assert derive_ocean_adjacent_outlet_cells(ocean, elevation, grid) == frozenset(
        {(0, 2), (1, 1), (1, 2), (2, 0), (2, 1)}
    )


def test_does_not_turn_nodata_or_ocean_cells_into_outlets():
    grid = GridSpec(rows=3, columns=3, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        ((None, 2.0, 2.0), (None, 1.0, 2.0), (2.0, 2.0, 2.0)),
    )
    ocean = (
        (True, True, False),
        (True, False, False),
        (False, False, False),
    )

    assert derive_ocean_adjacent_outlet_cells(ocean, elevation, grid) == frozenset(
        {(0, 2), (1, 1), (1, 2), (2, 0), (2, 1)}
    )


def test_diagonal_ocean_contact_counts_as_adjacency():
    grid = GridSpec(rows=3, columns=3, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        ((1.0, 1.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)),
    )
    ocean = (
        (True, False, False),
        (False, False, False),
        (False, False, False),
    )

    assert derive_ocean_adjacent_outlet_cells(ocean, elevation, grid) == frozenset(
        {(0, 1), (1, 0), (1, 1)}
    )


def test_rejects_malformed_masks_and_non_elevation_layers():
    grid = GridSpec(rows=2, columns=2, cell_size_m=10.0)
    elevation = RasterLayer("elevation", "elevation", "m", ((1.0, 1.0), (1.0, 1.0)))

    with pytest.raises(ValueError, match="dimensions"):
        derive_ocean_adjacent_outlet_cells(((True,), (False,)), elevation, grid)
    with pytest.raises(ValueError, match="booleans"):
        derive_ocean_adjacent_outlet_cells(
            ((1, False), (False, False)), elevation, grid
        )
    with pytest.raises(ValueError, match="semantic"):
        derive_ocean_adjacent_outlet_cells(
            ((True, False), (False, False)),
            RasterLayer(
                "temperature",
                "temperature",
                "C",
                ((1.0, 1.0), (1.0, 1.0)),
            ),
            grid,
        )
