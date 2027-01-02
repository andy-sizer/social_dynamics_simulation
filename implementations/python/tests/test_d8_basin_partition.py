"""Tests for deterministic D8 terminal-basin partition diagnostics."""

import pytest

from social_dynamics_simulation.geography.hydrology.d8_basins import (
    partition_d8_basins,
)
from social_dynamics_simulation.geography.world import GridSpec


def test_partitions_two_basins_and_distinguishes_outlet_from_sink():
    grid = GridSpec(rows=2, columns=3, cell_size_m=100.0)
    valid = frozenset(
        {(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)}
    )
    downstream = (
        ((0, 1), None, (0, 1)),
        ((1, 1), None, (1, 1)),
    )

    result = partition_d8_basins(
        downstream, valid, grid, outlet_cells=frozenset({(1, 1)})
    )

    assert result.terminal_cells == ((0, 1), (1, 1))
    assert result.outlet_cells == ((1, 1),)
    assert result.sink_cells == ((0, 1),)
    assert result.basin_sizes == (((0, 1), 2), ((1, 1), 4))
    assert result.basin_labels == (
        ((0, 1), (0, 1), (0, 1)),
        ((1, 1), (1, 1), (1, 1)),
    )
    assert result.valid_cell_count == 6


def test_preserves_nodata_and_single_cell_terminal_basins():
    grid = GridSpec(rows=1, columns=4, cell_size_m=50.0)
    valid = frozenset({(0, 0), (0, 2), (0, 3)})
    downstream = ((None, None, (0, 3), None),)

    result = partition_d8_basins(downstream, valid, grid)

    assert result.basin_labels == (((0, 0), None, (0, 3), (0, 3)),)
    assert result.terminal_cells == ((0, 0), (0, 3))
    assert result.sink_cells == ((0, 0), (0, 3))
    assert result.basin_sizes == (((0, 0), 1), ((0, 3), 2))


def test_rejects_cycle_and_link_across_nodata():
    grid = GridSpec(rows=1, columns=3, cell_size_m=50.0)

    with pytest.raises(ValueError, match="acyclic"):
        partition_d8_basins(
            (((0, 1), (0, 0), None),),
            frozenset({(0, 0), (0, 1), (0, 2)}),
            grid,
        )
    with pytest.raises(ValueError, match="valid in-grid"):
        partition_d8_basins(
            (((0, 1), None, None),),
            frozenset({(0, 0), (0, 2)}),
            grid,
        )


def test_rejects_non_adjacent_links_and_nonterminal_outlets():
    grid = GridSpec(rows=1, columns=4, cell_size_m=50.0)
    valid = frozenset({(0, 0), (0, 1), (0, 2), (0, 3)})

    with pytest.raises(ValueError, match="adjacent"):
        partition_d8_basins(
            (((0, 2), None, None, None),), valid, grid
        )
    with pytest.raises(ValueError, match="terminal"):
        partition_d8_basins(
            (((0, 1), None, None, None),),
            valid,
            grid,
            outlet_cells=frozenset({(0, 0)}),
        )


def test_rejects_outlet_cells_outside_valid_domain():
    grid = GridSpec(rows=1, columns=2, cell_size_m=50.0)

    with pytest.raises(ValueError, match="subset"):
        partition_d8_basins(
            ((None, None),),
            frozenset({(0, 0)}),
            grid,
            outlet_cells=frozenset({(0, 1)}),
        )

def test_summary_mode_omits_per_cell_labels_without_changing_basin_sizes():
    grid = GridSpec(rows=1, columns=3, cell_size_m=50.0)
    valid = frozenset({(0, 0), (0, 1), (0, 2)})
    downstream = (((0, 1), (0, 2), None),)

    result = partition_d8_basins(
        downstream, valid, grid, include_labels=False
    )

    assert result.basin_labels is None
    assert result.terminal_cells == ((0, 2),)
    assert result.basin_sizes == (((0, 2), 3),)


def test_rejects_non_boolean_label_option():
    grid = GridSpec(rows=1, columns=1, cell_size_m=50.0)

    with pytest.raises(ValueError, match="include_labels"):
        partition_d8_basins(((None,),), frozenset({(0, 0)}), grid, include_labels=1)
