"""Experimental least-cost terrain breaching for drainage comparison.

Interior sink plateaus are connected to a valid raster boundary by a path
minimising cumulative positive elevation gain. The path is lowered to create
a descending route. This is a diagnostic alternative, not a calibrated
geomorphic incision model or a production default.
"""

from __future__ import annotations

import heapq
import math
from collections import deque
from dataclasses import dataclass
from typing import cast

from social_dynamics_simulation.geography.world import Cell, GridSpec, RasterLayer


@dataclass(frozen=True, slots=True)
class BreachConditioningResult:
    """Breached elevation, D8 links and auditable path/cut diagnostics."""

    conditioned_elevation: RasterLayer
    downstream_cells: tuple[tuple[Cell | None, ...], ...]
    sink_cells_before: tuple[Cell, ...]
    breached_paths: tuple[tuple[Cell, ...], ...]
    cut_depth_m: RasterLayer
    breached_cell_count: int
    maximum_cut_depth_m: float
    total_cut_volume_m3: float
    search_visited_cell_count: int
    breached_path_count: int
    paths_included: bool


def _neighbours(cell: Cell, grid: GridSpec) -> tuple[Cell, ...]:
    row, column = cell
    return tuple(
        (r, c)
        for r in range(max(0, row - 1), min(grid.rows, row + 2))
        for c in range(max(0, column - 1), min(grid.columns, column + 2))
        if (r, c) != cell
    )


def _minimum_plateau_roots(
    values: tuple[tuple[float | None, ...], ...], grid: GridSpec
) -> tuple[Cell, ...]:
    valid = {
        (r, c)
        for r in range(1, grid.rows - 1)
        for c in range(1, grid.columns - 1)
        if values[r][c] is not None
    }
    unvisited = set(valid)
    roots: list[Cell] = []
    # Sorting once preserves the previous deterministic min(unvisited) order
    # without rescanning the remaining set for every distinct plateau.
    for start in sorted(valid):
        if start not in unvisited:
            continue
        height = float(values[start[0]][start[1]])
        queue = deque([start])
        plateau = {start}
        unvisited.remove(start)
        has_lower = False
        while queue:
            cell = queue.popleft()
            for neighbour in _neighbours(cell, grid):
                value = values[neighbour[0]][neighbour[1]]
                if value is None:
                    continue
                if float(value) < height:
                    has_lower = True
                elif float(value) == height and neighbour in unvisited:
                    unvisited.remove(neighbour)
                    plateau.add(neighbour)
                    queue.append(neighbour)
        if not has_lower:
            roots.append(min(plateau))
    return tuple(sorted(roots))


def _least_uphill_successors(
    values: tuple[tuple[float | None, ...], ...], grid: GridSpec
) -> tuple[dict[Cell, Cell | None], tuple[Cell, ...], int]:
    """Build least-uphill paths to any boundary with one reverse Dijkstra pass.

    For an original forward edge u -> v, the cost is positive ascent
    max(0, z(v) - z(u)). Starting at all valid boundary cells and relaxing
    reverse edges therefore computes the exact same least-ascent cost from
    every reachable cell to its cheapest boundary outlet in one search.
    """
    costs: dict[Cell, float] = {}
    successors: dict[Cell, Cell | None] = {}
    queue: list[tuple[float, int, int]] = []
    for row in range(grid.rows):
        for column in range(grid.columns):
            if (
                row in (0, grid.rows - 1) or column in (0, grid.columns - 1)
            ) and values[row][column] is not None:
                cell = (row, column)
                costs[cell] = 0.0
                successors[cell] = None
                heapq.heappush(queue, (0.0, row, column))

    settled_count = 0
    settled_order: list[Cell] = []
    while queue:
        cost, row, column = heapq.heappop(queue)
        cell = (row, column)
        if cost != costs.get(cell):
            continue
        settled_count += 1
        settled_order.append(cell)
        current_height = float(values[row][column])
        for predecessor in _neighbours(cell, grid):
            predecessor_height = values[predecessor[0]][predecessor[1]]
            if predecessor_height is None:
                continue
            candidate = cost + max(0.0, current_height - float(predecessor_height))
            previous = costs.get(predecessor)
            if previous is None or candidate < previous:
                costs[predecessor] = candidate
                successors[predecessor] = cell
                heapq.heappush(queue, (candidate, predecessor[0], predecessor[1]))
    return successors, tuple(settled_order), settled_count


def _path_to_boundary(
    source: Cell, successors: dict[Cell, Cell | None]
) -> tuple[Cell, ...] | None:
    """Reconstruct a deterministic source-to-boundary path."""
    if source not in successors:
        return None
    path = [source]
    visited = {source}
    current = source
    while successors[current] is not None:
        current = successors[current]
        if current in visited:
            return None
        path.append(current)
        visited.add(current)
    return tuple(path)


def breach_depressions_d8(
    elevation: RasterLayer,
    grid: GridSpec,
    *,
    minimum_drop_m: float = 0.01,
    maximum_cut_depth_m: float | None = None,
    include_paths: bool = True,
) -> BreachConditioningResult:
    """Carve least-uphill-cost paths from interior sink plateaus to the edge.

    The path cost is cumulative positive elevation gain on original terrain.
    Path cells are lowered to descend by at least minimum_drop_m per cell,
    scaled for diagonal distance. No-data is impassable. A maximum cut depth
    rejects paths requiring deeper excavation. Disconnected components remain
    sinks. This is a transparent diagnostic heuristic, not calibrated erosion.
    """
    if not isinstance(elevation, RasterLayer):
        raise TypeError("elevation must be a RasterLayer")
    if elevation.semantic != "elevation" or elevation.unit != "m":
        raise ValueError("elevation must use semantic='elevation' and unit='m'")
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if elevation.shape != (grid.rows, grid.columns):
        raise ValueError("elevation dimensions must match grid")
    if (
        isinstance(minimum_drop_m, bool)
        or not isinstance(minimum_drop_m, (int, float))
        or not math.isfinite(minimum_drop_m)
        or minimum_drop_m <= 0
    ):
        raise ValueError("minimum_drop_m must be finite and positive")
    if not isinstance(include_paths, bool):
        raise ValueError("include_paths must be a boolean")
    if maximum_cut_depth_m is not None and (
        isinstance(maximum_cut_depth_m, bool)
        or not isinstance(maximum_cut_depth_m, (int, float))
        or not math.isfinite(maximum_cut_depth_m)
        or maximum_cut_depth_m < 0
    ):
        raise ValueError("maximum_cut_depth_m must be finite and non-negative")

    conditioned = [list(row) for row in elevation.values]
    roots = _minimum_plateau_roots(elevation.values, grid)
    successors, settled_order, search_visited_cell_count = _least_uphill_successors(
        elevation.values, grid
    )
    paths: list[tuple[Cell, ...]] = []
    breached_path_count = 0
    if maximum_cut_depth_m is None:
        # The successor graph is a forest directed from each cell towards an
        # outlet. Reverse Dijkstra settlement order is therefore a topological
        # order from sink roots towards the boundary. Propagating the lowest
        # required elevation once per cell is equivalent to cutting every root
        # path in sequence, without reconstructing and storing all paths.
        required_targets = {
            root: cast(float, elevation.values[root[0]][root[1]])
            for root in roots
            if root in successors
        }
        for cell in reversed(settled_order):
            target_height = required_targets.get(cell)
            if target_height is None:
                continue
            successor = successors[cell]
            if successor is None:
                continue
            distance_factor = math.hypot(successor[0] - cell[0], successor[1] - cell[1])
            successor_height = cast(float, elevation.values[successor[0]][successor[1]])
            next_target = min(
                successor_height,
                target_height - float(minimum_drop_m) * distance_factor,
            )
            previous_target = required_targets.get(successor)
            if previous_target is None or next_target < previous_target:
                required_targets[successor] = next_target
        for (row, column), target in required_targets.items():
            conditioned[row][column] = min(
                cast(float, conditioned[row][column]), target
            )
        reachable_roots = tuple(root for root in roots if root in successors)
        breached_path_count = len(reachable_roots)
        if include_paths:
            paths.extend(
                path
                for root in reachable_roots
                if (path := _path_to_boundary(root, successors)) is not None
            )
    else:
        # With a cut-depth cap, each complete root path must be evaluated
        # before it is accepted or rejected. Keep the explicit per-path
        # calculation for that less-common diagnostic mode.
        for root in roots:
            path = _path_to_boundary(root, successors)
            if path is None:
                continue
            proposed: list[tuple[Cell, float]] = []
            previous_cell = root
            previous_height = float(conditioned[root[0]][root[1]])
            for cell in path[1:]:
                row, column = cell
                distance_factor = math.hypot(
                    cell[0] - previous_cell[0], cell[1] - previous_cell[1]
                )
                target = min(
                    float(conditioned[row][column]),
                    previous_height - float(minimum_drop_m) * distance_factor,
                )
                proposed.append((cell, target))
                previous_cell = cell
                previous_height = target
            required_cut = max(
                (
                    float(conditioned[cell[0]][cell[1]]) - target
                    for cell, target in proposed
                ),
                default=0.0,
            )
            if required_cut > maximum_cut_depth_m:
                continue
            for (row, column), target in proposed:
                conditioned[row][column] = target
            if proposed:
                breached_path_count += 1
                if include_paths:
                    paths.append(path)
    downstream: list[list[Cell | None]] = [
        [None for _ in range(grid.columns)] for _ in range(grid.rows)
    ]
    for row in range(grid.rows):
        for column in range(grid.columns):
            height = conditioned[row][column]
            if (
                height is None
                or row in (0, grid.rows - 1)
                or column in (0, grid.columns - 1)
            ):
                continue
            best_gradient = 0.0
            best: Cell | None = None
            for neighbour in _neighbours((row, column), grid):
                other = conditioned[neighbour[0]][neighbour[1]]
                if other is None or other >= height:
                    continue
                distance = grid.cell_size_m * math.hypot(
                    neighbour[0] - row, neighbour[1] - column
                )
                gradient = (height - other) / distance
                if gradient > best_gradient:
                    best_gradient = gradient
                    best = neighbour
            downstream[row][column] = best

    cut_depth = tuple(
        tuple(
            None
            if elevation.values[r][c] is None
            else float(elevation.values[r][c]) - float(conditioned[r][c])
            for c in range(grid.columns)
        )
        for r in range(grid.rows)
    )
    positive = [
        value for row in cut_depth for value in row if value is not None and value > 0
    ]
    cell_area = grid.cell_size_m * grid.cell_size_m
    return BreachConditioningResult(
        conditioned_elevation=RasterLayer(
            f"{elevation.layer_id}-breached",
            "elevation",
            "m",
            tuple(tuple(row) for row in conditioned),
            provenance=elevation.provenance,
        ),
        downstream_cells=tuple(tuple(row) for row in downstream),
        sink_cells_before=roots,
        breached_paths=tuple(paths),
        cut_depth_m=RasterLayer(
            f"{elevation.layer_id}-breach-cut-depth",
            "breach_cut_depth",
            "m",
            cut_depth,
            provenance=elevation.provenance,
        ),
        breached_cell_count=len(positive),
        maximum_cut_depth_m=max(positive, default=0.0),
        total_cut_volume_m3=sum(positive) * cell_area,
        search_visited_cell_count=search_visited_cell_count,
        breached_path_count=breached_path_count,
        paths_included=include_paths,
    )
