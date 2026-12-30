"""Derive explicit coastal outlets from an independently supplied ocean mask."""

from __future__ import annotations

from social_dynamics_simulation.geography.world import Cell, GridSpec, RasterLayer


def derive_ocean_adjacent_outlet_cells(
    ocean_mask: tuple[tuple[bool, ...], ...],
    elevation: RasterLayer,
    grid: GridSpec,
) -> frozenset[Cell]:
    """Return valid land-side cells adjacent to mapped ocean cells.

    The mask uses SDS grid orientation: row zero is the southernmost row.
    True denotes ocean. The caller must supply an ocean-only mask; inland lakes
    are not inferred. Eight-neighbour adjacency includes diagonal contacts.
    Ocean cells and DEM no-data cells are never returned as outlets.
    """
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(elevation, RasterLayer):
        raise TypeError("elevation must be a RasterLayer")
    if elevation.semantic != "elevation" or elevation.unit != "m":
        raise ValueError("elevation must use semantic='elevation' and unit='m'")
    if elevation.shape != (grid.rows, grid.columns):
        raise ValueError("elevation dimensions must match grid")
    if not isinstance(ocean_mask, tuple) or len(ocean_mask) != grid.rows:
        raise ValueError("ocean_mask dimensions must match grid")
    for row in ocean_mask:
        if not isinstance(row, tuple) or len(row) != grid.columns:
            raise ValueError("ocean_mask dimensions must match grid")
        if any(type(value) is not bool for value in row):
            raise ValueError("ocean_mask values must be booleans")

    outlets: set[Cell] = set()
    for row in range(grid.rows):
        for column in range(grid.columns):
            if ocean_mask[row][column] or elevation.values[row][column] is None:
                continue
            adjacent = any(
                ocean_mask[neighbour_row][neighbour_column]
                for neighbour_row in range(max(0, row - 1), min(grid.rows, row + 2))
                for neighbour_column in range(
                    max(0, column - 1), min(grid.columns, column + 2)
                )
                if (neighbour_row, neighbour_column) != (row, column)
            )
            if adjacent:
                outlets.add((row, column))
    return frozenset(outlets)
