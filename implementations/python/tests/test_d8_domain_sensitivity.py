"""Controlled D8 graph experiments for finite-domain and no-data-edge effects."""

from social_dynamics_simulation.geography.hydrology.d8_basins import (
    partition_d8_basins,
)
from social_dynamics_simulation.geography.world import GridSpec


def test_upstream_domain_truncation_removes_contributing_cells_without_changing_outlet():
    """Cropping an upstream strip reduces the represented basin by that strip."""
    full_grid = GridSpec(rows=4, columns=3, cell_size_m=500.0)
    full_valid = frozenset((row, column) for row in range(4) for column in range(3))
    full_graph = (
        ((1, 0), (1, 1), (1, 2)),
        ((2, 1), (2, 1), (2, 1)),
        ((3, 1), (3, 1), (3, 1)),
        ((3, 1), None, (3, 1)),
    )
    full = partition_d8_basins(
        full_graph,
        full_valid,
        full_grid,
        outlet_cells=frozenset({(3, 1)}),
    )

    # The same local graph after removing the upstream-most row.
    cropped_grid = GridSpec(rows=3, columns=3, cell_size_m=500.0)
    cropped_graph = (
        ((1, 1), (1, 1), (1, 1)),
        ((2, 1), (2, 1), (2, 1)),
        ((2, 1), None, (2, 1)),
    )
    cropped_valid = frozenset((row, column) for row in range(3) for column in range(3))
    cropped = partition_d8_basins(
        cropped_graph,
        cropped_valid,
        cropped_grid,
        outlet_cells=frozenset({(2, 1)}),
    )

    assert full.terminal_cells == ((3, 1),)
    assert cropped.terminal_cells == ((2, 1),)
    assert full.basin_sizes == (((3, 1), 12),)
    assert cropped.basin_sizes == (((2, 1), 9),)
    assert full.valid_cell_count - cropped.valid_cell_count == 3
    full_basin_size = full.basin_sizes[0][1]
    cropped_basin_size = cropped.basin_sizes[0][1]
    assert cropped_basin_size == full_basin_size * 0.75


def test_nodata_strip_splits_one_connected_basin_into_two_terminal_basins():
    """A no-data barrier can split a graph even when surrounding terrain is connected."""
    grid = GridSpec(rows=3, columns=3, cell_size_m=500.0)

    connected_valid = frozenset(
        (row, column) for row in range(3) for column in range(3)
    )
    connected_graph = (
        ((0, 1), (1, 1), (1, 2)),
        ((1, 1), (2, 2), (2, 2)),
        ((2, 1), (2, 2), None),
    )
    connected = partition_d8_basins(
        connected_graph,
        connected_valid,
        grid,
        outlet_cells=frozenset({(2, 2)}),
    )

    # Removing the centre column leaves two independent three-cell components.
    split_valid = frozenset({(0, 0), (1, 0), (2, 0), (0, 2), (1, 2), (2, 2)})
    split_graph = (
        ((1, 0), None, (1, 2)),
        ((2, 0), None, (2, 2)),
        (None, None, None),
    )
    split = partition_d8_basins(split_graph, split_valid, grid)

    assert connected.terminal_cells == ((2, 2),)
    assert connected.basin_sizes == (((2, 2), 9),)
    assert split.terminal_cells == ((2, 0), (2, 2))
    assert split.basin_sizes == (((2, 0), 3), ((2, 2), 3))
    assert split.valid_cell_count == 6
    assert sum(size for _, size in split.basin_sizes) == split.valid_cell_count
