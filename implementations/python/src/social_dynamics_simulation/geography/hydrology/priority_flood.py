"""Priority-Flood depression conditioning and deterministic flat routing.

This is an explicit alternative to raw steepest-lower-neighbour D8 routing.
It fills interior depressions to their lowest spill elevation, then resolves
equal-elevation flats using the Priority-Flood parent tree. Outer valid grid
boundary cells are outlets. Valid components disconnected from that boundary
by no-data are treated as closed basins with a lowest-cell root.
"""

from __future__ import annotations

import dataclasses
import heapq
import math
from dataclasses import dataclass

from social_dynamics_simulation.geography.provenance import GeographicTransformation
from social_dynamics_simulation.geography.world import Cell, GridSpec, RasterLayer


@dataclass(frozen=True, slots=True)
class PriorityFloodConditioningResult:
    """Conditioned elevation, acyclic D8 graph and depression diagnostics."""

    conditioned_elevation: RasterLayer
    fill_depth_m: RasterLayer
    downstream_cells: tuple[tuple[Cell | None, ...], ...]
    filled_cell_count: int
    maximum_fill_depth_m: float
    closed_component_root_cells: tuple[Cell, ...]
    outlet_cells: tuple[Cell, ...]
    explicit_outlet_cells: tuple[Cell, ...]
    depth_limited_root_cells: tuple[Cell, ...]

    def __post_init__(self) -> None:
        shape = self.conditioned_elevation.shape
        if self.conditioned_elevation.semantic != "elevation":
            raise ValueError("conditioned elevation must have elevation semantic")
        if self.conditioned_elevation.unit != "m":
            raise ValueError("conditioned elevation must use metres")
        if self.fill_depth_m.semantic != "depression_fill_depth":
            raise ValueError("fill-depth layer has invalid semantic")
        if self.fill_depth_m.unit != "m":
            raise ValueError("fill-depth layer must use metres")
        if self.fill_depth_m.shape != shape:
            raise ValueError("conditioned elevation and fill depth shapes must match")
        if len(self.downstream_cells) != shape[0] or any(
            len(row) != shape[1] for row in self.downstream_cells
        ):
            raise ValueError(
                "downstream graph dimensions must match conditioned elevation"
            )
        if type(self.filled_cell_count) is not int or self.filled_cell_count < 0:
            raise ValueError("filled_cell_count must be a non-negative integer")
        if (
            isinstance(self.maximum_fill_depth_m, bool)
            or not isinstance(self.maximum_fill_depth_m, (int, float))
            or not math.isfinite(self.maximum_fill_depth_m)
            or self.maximum_fill_depth_m < 0
        ):
            raise ValueError("maximum_fill_depth_m must be finite and non-negative")


def priority_flood_condition_d8(
    elevation: RasterLayer,
    grid: GridSpec,
    *,
    additional_outlet_cells: frozenset[Cell] = frozenset(),
    boundary_outlet_cells: frozenset[Cell] | None = None,
    maximum_fill_depth_m: float | None = None,
) -> PriorityFloodConditioningResult:
    """Fill depressions and resolve flats using a deterministic Priority-Flood.

    By default, the algorithm seeds all valid outer-boundary cells. Supplying
    ``boundary_outlet_cells`` replaces that default with an explicit subset of
    valid boundary cells, allowing outlet-placement sensitivity experiments.
    A valid component that
    cannot reach the outer boundary because of no-data barriers is seeded at
    its lowest cell and reported as a closed-component root. Each newly visited
    cell records the already-visited cell from which it was reached. The
    resulting parent tree resolves flats without adding an arbitrary epsilon
    to elevations. Strictly lower conditioned neighbours take precedence;
    otherwise the parent link provides a deterministic flat route.

    ``maximum_fill_depth_m`` optionally prevents cells from being raised by
    more than the supplied depth. Blocked depressions are retained as sinks.
    Each connected local-minimum plateau in a depth-limited remainder is
    seeded separately and reported in
    ``depth_limited_root_cells``; sinks are not silently breached or connected
    to an uphill parent. ``None`` preserves unbounded
    Priority-Flood behaviour.

    This is a single-flow D8 conditioning method. It is not a breach algorithm
    or a multiple-flow method, and a depth-limited sink is not evidence of a
    real closed basin.
    """
    if not isinstance(elevation, RasterLayer):
        raise TypeError("elevation must be a RasterLayer")
    if elevation.semantic != "elevation" or elevation.unit != "m":
        raise ValueError("elevation must use semantic='elevation' and unit='m'")
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if elevation.shape != (grid.rows, grid.columns):
        raise ValueError("elevation dimensions must match grid")
    if maximum_fill_depth_m is not None and (
        isinstance(maximum_fill_depth_m, bool)
        or not isinstance(maximum_fill_depth_m, (int, float))
        or not math.isfinite(maximum_fill_depth_m)
        or maximum_fill_depth_m < 0
    ):
        raise ValueError("maximum_fill_depth_m must be finite and non-negative")
    if not isinstance(additional_outlet_cells, frozenset):
        raise TypeError("additional_outlet_cells must be a frozenset")
    if boundary_outlet_cells is not None and not isinstance(
        boundary_outlet_cells, frozenset
    ):
        raise TypeError("boundary_outlet_cells must be a frozenset or None")
    for cell in additional_outlet_cells:
        if (
            not isinstance(cell, tuple)
            or len(cell) != 2
            or any(type(index) is not int for index in cell)
            or not grid.contains(cell)
        ):
            raise ValueError("additional outlet cells must be in-grid integer cells")
        if elevation.values[cell[0]][cell[1]] is None:
            raise ValueError("additional outlet cells must reference valid elevation")

    rows, columns = grid.rows, grid.columns
    for cell in boundary_outlet_cells or ():
        if (
            not isinstance(cell, tuple)
            or len(cell) != 2
            or any(type(index) is not int for index in cell)
            or not grid.contains(cell)
            or (
                cell[0] not in (0, rows - 1)
                and cell[1] not in (0, columns - 1)
            )
        ):
            raise ValueError("boundary outlet cells must be in-grid boundary cells")
        if elevation.values[cell[0]][cell[1]] is None:
            raise ValueError("boundary outlet cells must reference valid elevation")
    rows, columns = grid.rows, grid.columns
    conditioned: list[list[float | None]] = [list(row) for row in elevation.values]
    parent: dict[Cell, Cell | None] = {}
    visited: set[Cell] = set()
    closed_roots: list[Cell] = []
    depth_limited_roots: list[Cell] = []
    depth_limited_cells: set[Cell] = set()
    queue: list[tuple[float, int, int]] = []
    remaining_queue = [
        (float(elevation.values[row][column]), row, column)
        for row in range(rows)
        for column in range(columns)
        if elevation.values[row][column] is not None
    ]
    heapq.heapify(remaining_queue)

    def seed(cell: Cell, *, closed: bool, depth_limited: bool = False) -> None:
        row, column = cell
        if cell in visited or elevation.values[row][column] is None:
            return
        visited.add(cell)
        parent[cell] = None
        heapq.heappush(queue, (float(elevation.values[row][column]), row, column))
        if closed:
            closed_roots.append(cell)
        if depth_limited:
            depth_limited_roots.append(cell)

    selected_boundary_outlets = (
        {
            (row, column)
            for row in range(rows)
            for column in range(columns)
            if row in (0, rows - 1) or column in (0, columns - 1)
            if elevation.values[row][column] is not None
        }
        if boundary_outlet_cells is None
        else set(boundary_outlet_cells)
    )
    for cell in sorted(selected_boundary_outlets):
        seed(cell, closed=False)
    for cell in sorted(additional_outlet_cells):
        seed(cell, closed=False)

    while True:
        while queue:
            spill_height, row, column = heapq.heappop(queue)
            current = (row, column)
            for neighbour_row in range(max(0, row - 1), min(rows, row + 2)):
                for neighbour_column in range(
                    max(0, column - 1), min(columns, column + 2)
                ):
                    neighbour = (neighbour_row, neighbour_column)
                    if neighbour == current or neighbour in visited:
                        continue
                    source_height = elevation.values[neighbour_row][neighbour_column]
                    if source_height is None:
                        continue
                    filled_height = max(float(source_height), spill_height)
                    if (
                        maximum_fill_depth_m is not None
                        and filled_height - float(source_height) > maximum_fill_depth_m
                    ):
                        depth_limited_cells.add(neighbour)
                        continue
                    visited.add(neighbour)
                    conditioned[neighbour_row][neighbour_column] = filled_height
                    parent[neighbour] = current
                    heapq.heappush(
                        queue, (filled_height, neighbour_row, neighbour_column)
                    )
        root = None
        while remaining_queue:
            _, root_row, root_column = heapq.heappop(remaining_queue)
            candidate = (root_row, root_column)
            if candidate not in visited:
                root = candidate
                break
        if root is None:
            break
        component = [root]
        component_seen = {root}
        depth_limited = False
        while component:
            component_cell = component.pop()
            if component_cell in depth_limited_cells:
                depth_limited = True
            component_row, component_column = component_cell
            for neighbour_row in range(
                max(0, component_row - 1), min(rows, component_row + 2)
            ):
                for neighbour_column in range(
                    max(0, component_column - 1),
                    min(columns, component_column + 2),
                ):
                    neighbour = (neighbour_row, neighbour_column)
                    if (
                        neighbour == component_cell
                        or neighbour in visited
                        or neighbour in component_seen
                        or elevation.values[neighbour_row][neighbour_column] is None
                    ):
                        continue
                    component_seen.add(neighbour)
                    component.append(neighbour)
        if not depth_limited:
            seed(root, closed=True)
            continue

        # A fill-depth cap can leave several local minima connected by a
        # saddle that is passable from one minimum but not fillable from the
        # external boundary. Seeding only the globally lowest cell lets its
        # second flood swallow the other minima. Seed one root per connected
        # equal-height local-minimum plateau instead.
        component_cells = component_seen
        unclassified = set(component_cells)
        local_minimum_roots: list[Cell] = []
        while unclassified:
            plateau_start = min(unclassified)
            plateau_height = float(elevation.values[plateau_start[0]][plateau_start[1]])
            plateau = [plateau_start]
            plateau_cells = {plateau_start}
            unclassified.remove(plateau_start)
            has_lower_neighbour = False
            while plateau:
                plateau_cell = plateau.pop()
                plateau_row, plateau_column = plateau_cell
                for neighbour_row in range(
                    max(0, plateau_row - 1), min(rows, plateau_row + 2)
                ):
                    for neighbour_column in range(
                        max(0, plateau_column - 1),
                        min(columns, plateau_column + 2),
                    ):
                        neighbour = (neighbour_row, neighbour_column)
                        if (
                            neighbour not in component_cells
                            or neighbour == plateau_cell
                        ):
                            continue
                        neighbour_height = float(
                            elevation.values[neighbour_row][neighbour_column]
                        )
                        if neighbour_height < plateau_height:
                            has_lower_neighbour = True
                        elif (
                            neighbour_height == plateau_height
                            and neighbour in unclassified
                        ):
                            unclassified.remove(neighbour)
                            plateau_cells.add(neighbour)
                            plateau.append(neighbour)
            if not has_lower_neighbour:
                local_minimum_roots.append(min(plateau_cells))

        for minimum_root in sorted(local_minimum_roots):
            seed(minimum_root, closed=False, depth_limited=True)

    downstream: list[list[Cell | None]] = [
        [None for _ in range(columns)] for _ in range(rows)
    ]
    for cell in visited:
        row, column = cell
        height = conditioned[row][column]
        if (
            row == 0
            or column == 0
            or row == rows - 1
            or column == columns - 1
            or cell in additional_outlet_cells
            or parent[cell] is None
        ):
            continue
        best_gradient = 0.0
        best_cell: Cell | None = None
        for neighbour_row in range(max(0, row - 1), min(rows, row + 2)):
            for neighbour_column in range(max(0, column - 1), min(columns, column + 2)):
                neighbour = (neighbour_row, neighbour_column)
                if neighbour == cell or neighbour not in visited:
                    continue
                neighbour_height = conditioned[neighbour_row][neighbour_column]
                if neighbour_height is None or neighbour_height >= height:
                    continue
                distance_m = grid.cell_size_m * math.hypot(
                    neighbour_row - row, neighbour_column - column
                )
                gradient = (height - neighbour_height) / distance_m
                if gradient > best_gradient:
                    best_gradient = gradient
                    best_cell = neighbour
        downstream[row][column] = best_cell if best_cell is not None else parent[cell]

    fill_depth: list[list[float | None]] = [
        [
            None
            if elevation.values[row][column] is None
            else float(conditioned[row][column]) - float(elevation.values[row][column])
            for column in range(columns)
        ]
        for row in range(rows)
    ]
    positive_depths = [
        value
        for row in fill_depth
        for value in row
        if value is not None and value > 0.0
    ]
    if elevation.provenance is not None:
        transformation = GeographicTransformation(
            operation="priority_flood_depression_conditioning",
            software="Social Dynamics Simulation",
            software_version="V3.0.5",
            parameters=(
                ("neighbourhood", "D8"),
                ("flat_resolution", "priority-flood-parent-tree"),
                (
                    "outer_boundary",
                    "all-valid-cells-are-outlets"
                    if boundary_outlet_cells is None
                    else "explicit-boundary-outlet-mask",
                ),
                ("boundary_outlet_cells_count", str(len(selected_boundary_outlets))),
                ("nodata_disconnected_components", "lowest-cell-closed-root"),
                (
                    "additional_outlet_cells_count",
                    str(len(additional_outlet_cells)),
                ),
                (
                    "maximum_fill_depth_m",
                    "unbounded"
                    if maximum_fill_depth_m is None
                    else str(maximum_fill_depth_m),
                ),
            ),
        )
        provenance = dataclasses.replace(
            elevation.provenance,
            transformations=elevation.provenance.transformations + (transformation,),
        )
    else:
        provenance = None

    conditioned_layer = RasterLayer(
        layer_id=f"{elevation.layer_id}-priority-flood-conditioned",
        semantic="elevation",
        unit="m",
        values=tuple(tuple(row) for row in conditioned),
        provenance=provenance,
    )
    fill_layer = RasterLayer(
        layer_id=f"{elevation.layer_id}-depression-fill-depth",
        semantic="depression_fill_depth",
        unit="m",
        values=tuple(tuple(row) for row in fill_depth),
        provenance=provenance,
    )
    explicit_outlets = tuple(sorted(additional_outlet_cells))
    outlets = tuple(sorted(selected_boundary_outlets | set(explicit_outlets)))
    return PriorityFloodConditioningResult(
        conditioned_elevation=conditioned_layer,
        fill_depth_m=fill_layer,
        downstream_cells=tuple(tuple(row) for row in downstream),
        filled_cell_count=len(positive_depths),
        maximum_fill_depth_m=max(positive_depths, default=0.0),
        closed_component_root_cells=tuple(sorted(closed_roots)),
        outlet_cells=outlets,
        explicit_outlet_cells=explicit_outlets,
        depth_limited_root_cells=tuple(sorted(depth_limited_roots)),
    )
