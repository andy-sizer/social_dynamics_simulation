"""Scale-aware contributing-area diagnostics for terrain-derived D8 networks.

This module derives upstream contributing area from the canonical D8 graph.
It does not modify routing or claim that HydroRIVERS is ground truth.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

from geography_world import Cell, GridSpec, RasterLayer


def derive_d8_downstream_cells(
    elevation: RasterLayer, grid: GridSpec
) -> tuple[tuple[Cell | None, ...], ...]:
    """Derive steepest-lower-neighbour D8 links without artificial runoff.

    Boundary cells are treated as domain outlets, matching the explicit
    boundary-outlet policy used by the current surface-runoff router.
    """
    if not isinstance(elevation, RasterLayer):
        raise TypeError("elevation must be a RasterLayer")
    if elevation.semantic != "elevation" or elevation.unit != "m":
        raise ValueError("elevation must use semantic='elevation' and unit='m'")
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if elevation.shape != (grid.rows, grid.columns):
        raise ValueError("elevation dimensions must match grid")

    downstream: list[list[Cell | None]] = [
        [None for _ in range(grid.columns)] for _ in range(grid.rows)
    ]
    for row in range(grid.rows):
        for column in range(grid.columns):
            height = elevation.values[row][column]
            if height is None or (
                row == 0
                or column == 0
                or row == grid.rows - 1
                or column == grid.columns - 1
            ):
                continue
            best_gradient = 0.0
            best_cell: Cell | None = None
            for neighbour_row in range(max(0, row - 1), min(grid.rows, row + 2)):
                for neighbour_column in range(
                    max(0, column - 1), min(grid.columns, column + 2)
                ):
                    if (neighbour_row, neighbour_column) == (row, column):
                        continue
                    neighbour_height = elevation.values[neighbour_row][neighbour_column]
                    if neighbour_height is None:
                        continue
                    distance_m = grid.cell_size_m * math.hypot(
                        neighbour_row - row, neighbour_column - column
                    )
                    gradient = (height - neighbour_height) / distance_m
                    if gradient > best_gradient:
                        best_gradient = gradient
                        best_cell = (neighbour_row, neighbour_column)
            downstream[row][column] = best_cell
    return tuple(tuple(row) for row in downstream)


@dataclass(frozen=True, slots=True)
class D8ContributingAreaResult:
    """Per-cell upstream area and cells meeting an explicit channel threshold."""

    contributing_area_km2: tuple[tuple[float | None, ...], ...]
    channel_candidate_cells: frozenset[Cell]
    minimum_contributing_area_km2: float
    valid_cell_count: int


def derive_d8_channel_candidates(
    downstream_cells: tuple[tuple[Cell | None, ...], ...],
    valid_cells: frozenset[Cell],
    grid: GridSpec,
    *,
    minimum_contributing_area_km2: float,
) -> D8ContributingAreaResult:
    """Accumulate upstream cell area along an acyclic D8 graph.

    Each valid cell contributes its own area exactly once. Cells with no
    downstream link are retained as sinks/outlets. The function distinguishes
    valid cells from no-data cells explicitly and rejects links across that
    boundary. It is a contributing-area diagnostic, not a discharge estimate.
    """
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(downstream_cells, tuple) or len(downstream_cells) != grid.rows:
        raise ValueError("downstream_cells dimensions must match grid")
    if any(
        not isinstance(row, tuple) or len(row) != grid.columns
        for row in downstream_cells
    ):
        raise ValueError("downstream_cells dimensions must match grid")
    if not isinstance(valid_cells, frozenset):
        raise TypeError("valid_cells must be a frozenset")
    if any(
        not isinstance(cell, tuple)
        or len(cell) != 2
        or any(type(index) is not int for index in cell)
        or not grid.contains(cell)
        for cell in valid_cells
    ):
        raise ValueError("valid_cells must contain in-grid integer cells")
    if (
        isinstance(minimum_contributing_area_km2, bool)
        or not isinstance(minimum_contributing_area_km2, (int, float))
        or not math.isfinite(minimum_contributing_area_km2)
        or minimum_contributing_area_km2 <= 0
    ):
        raise ValueError("minimum_contributing_area_km2 must be finite and positive")

    upstream_count = {cell: 0 for cell in valid_cells}
    area_cells = {cell: 1 for cell in valid_cells}
    downstream: dict[Cell, Cell] = {}
    for cell in valid_cells:
        row, column = cell
        target = downstream_cells[row][column]
        if target is None:
            continue
        if (
            not isinstance(target, tuple)
            or len(target) != 2
            or any(type(index) is not int for index in target)
            or target not in valid_cells
        ):
            raise ValueError("D8 links must target valid in-grid cells")
        if target == cell:
            raise ValueError("D8 links cannot target the source cell")
        downstream[cell] = target
        upstream_count[target] += 1

    ready = deque(sorted(cell for cell, count in upstream_count.items() if count == 0))
    processed = 0
    while ready:
        cell = ready.popleft()
        processed += 1
        target = downstream.get(cell)
        if target is None:
            continue
        area_cells[target] += area_cells[cell]
        upstream_count[target] -= 1
        if upstream_count[target] == 0:
            ready.append(target)

    if processed != len(valid_cells):
        raise ValueError("D8 downstream graph must be acyclic")

    cell_area_km2 = grid.cell_size_m * grid.cell_size_m / 1_000_000.0
    areas: list[list[float | None]] = [
        [None for _ in range(grid.columns)] for _ in range(grid.rows)
    ]
    candidates: set[Cell] = set()
    for cell, count in area_cells.items():
        area = count * cell_area_km2
        areas[cell[0]][cell[1]] = area
        if area >= minimum_contributing_area_km2:
            candidates.add(cell)

    return D8ContributingAreaResult(
        contributing_area_km2=tuple(tuple(row) for row in areas),
        channel_candidate_cells=frozenset(candidates),
        minimum_contributing_area_km2=float(minimum_contributing_area_km2),
        valid_cell_count=len(valid_cells),
    )
