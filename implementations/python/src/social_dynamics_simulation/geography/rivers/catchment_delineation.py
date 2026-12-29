"""Partition local D8 runoff into non-overlapping river-reach catchments.

Each source cell follows its D8 downstream links until the first declared
river-reach cell is encountered. Its local runoff volume is assigned once to
that reach's catchment. Cells that never reach a declared river cell remain
explicitly unassigned rather than being silently discarded or duplicated.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from geography_world import Cell, RasterLayer
from river_reach_network import CatchmentRunoff


@dataclass(frozen=True, slots=True)
class RiverCatchmentDelineationResult:
    """Unique source-cell partition and volume-accounting diagnostics."""

    schema_version: str
    catchments: tuple[CatchmentRunoff, ...]
    unassigned_source_cells: tuple[Cell, ...]
    total_runoff_volume_m3: float
    assigned_runoff_volume_m3: float
    unassigned_runoff_volume_m3: float
    balance_error_m3: float

    def __post_init__(self) -> None:
        if self.schema_version != "sds-river-catchment-delineation-v1":
            raise ValueError("unsupported river catchment delineation schema")
        for name, value in (
            ("total_runoff_volume_m3", self.total_runoff_volume_m3),
            ("assigned_runoff_volume_m3", self.assigned_runoff_volume_m3),
            ("unassigned_runoff_volume_m3", self.unassigned_runoff_volume_m3),
            ("balance_error_m3", self.balance_error_m3),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{name} must be finite")
        if (
            min(
                self.total_runoff_volume_m3,
                self.assigned_runoff_volume_m3,
                self.unassigned_runoff_volume_m3,
            )
            < 0
        ):
            raise ValueError("runoff volumes must be non-negative")
        tolerance = max(1e-12, self.total_runoff_volume_m3 * 1e-12)
        if abs(self.balance_error_m3) > tolerance:
            raise ValueError("catchment runoff water balance does not close")


def delineate_river_catchments(
    runoff: RasterLayer,
    downstream_cells: tuple[tuple[Cell | None, ...], ...],
    reach_cells: tuple[tuple[str, tuple[Cell, ...]], ...],
    *,
    cell_size_m: float,
) -> RiverCatchmentDelineationResult:
    """Assign each local runoff cell to the first downstream river reach.

    Runoff depth is in millimetres and is converted to cubic metres using the
    regular cell area. D8 links must be in-bounds and terminate at valid runoff
    cells. Reach-cell sets must be non-overlapping. The D8 graph is checked
    for cycles while paths are traversed. This function consumes local runoff
    depths, never accumulated D8 volumes.
    """
    if runoff.semantic != "runoff" or runoff.unit != "mm":
        raise ValueError("runoff must have semantic 'runoff' and unit 'mm'")
    rows, columns = runoff.shape
    if (
        not isinstance(downstream_cells, tuple)
        or len(downstream_cells) != rows
        or any(
            not isinstance(row, tuple) or len(row) != columns
            for row in downstream_cells
        )
    ):
        raise ValueError("downstream_cells dimensions must match runoff")
    if not isinstance(reach_cells, tuple) or not reach_cells:
        raise ValueError("reach_cells must be a non-empty tuple")
    if (
        isinstance(cell_size_m, bool)
        or not isinstance(cell_size_m, (int, float))
        or not math.isfinite(cell_size_m)
        or cell_size_m <= 0
    ):
        raise ValueError("cell_size_m must be finite and positive")

    cell_to_reach: dict[Cell, str] = {}
    reach_ids: set[str] = set()
    for reach_id, cells in reach_cells:
        if not isinstance(reach_id, str) or not reach_id.strip():
            raise ValueError("reach IDs must be non-empty strings")
        if reach_id in reach_ids:
            raise ValueError("reach IDs must be unique")
        reach_ids.add(reach_id)
        if not isinstance(cells, tuple) or not cells:
            raise ValueError("each reach must contain at least one cell")
        for cell in cells:
            if (
                not isinstance(cell, tuple)
                or len(cell) != 2
                or any(type(index) is not int for index in cell)
                or not (0 <= cell[0] < rows and 0 <= cell[1] < columns)
            ):
                raise ValueError("reach cells must be in-bounds integer cells")
            if runoff.values[cell[0]][cell[1]] is None:
                raise ValueError("reach cells must have valid runoff cells")
            if cell in cell_to_reach:
                raise ValueError("river reach cell sets must not overlap")
            cell_to_reach[cell] = reach_id

    for row in range(rows):
        for column in range(columns):
            target = downstream_cells[row][column]
            if target is None:
                continue
            if (
                not isinstance(target, tuple)
                or len(target) != 2
                or any(type(index) is not int for index in target)
                or not (0 <= target[0] < rows and 0 <= target[1] < columns)
            ):
                raise ValueError("downstream links must be in-bounds integer cells")
            if runoff.values[row][column] is None:
                raise ValueError("no-data runoff cells cannot have downstream links")
            if runoff.values[target[0]][target[1]] is None:
                raise ValueError("downstream links must target valid runoff cells")

    area_m2 = cell_size_m * cell_size_m
    assigned: dict[str, list[Cell]] = {reach_id: [] for reach_id in reach_ids}
    volumes: dict[str, float] = {reach_id: 0.0 for reach_id in reach_ids}
    unassigned_cells: list[Cell] = []
    unassigned_volume = 0.0
    total_volume = 0.0

    for row in range(rows):
        for column in range(columns):
            depth_mm = runoff.values[row][column]
            if depth_mm is None:
                continue
            if depth_mm < 0:
                raise ValueError("runoff depth must be non-negative")
            cell = (row, column)
            local_volume = depth_mm / 1000.0 * area_m2
            total_volume += local_volume
            current: Cell | None = cell
            visited: set[Cell] = set()
            target_reach: str | None = None
            while current is not None:
                if current in visited:
                    raise ValueError("D8 downstream graph must be acyclic")
                visited.add(current)
                target_reach = cell_to_reach.get(current)
                if target_reach is not None:
                    break
                current = downstream_cells[current[0]][current[1]]
            if target_reach is None:
                unassigned_cells.append(cell)
                unassigned_volume += local_volume
            else:
                assigned[target_reach].append(cell)
                volumes[target_reach] += local_volume

    catchments = tuple(
        CatchmentRunoff(
            catchment_id=f"catchment-for-{reach_id}",
            outlet_reach_id=reach_id,
            runoff_volume_m3=volumes[reach_id],
            source_cells=tuple(assigned[reach_id]),
        )
        for reach_id in sorted(reach_ids)
        if assigned[reach_id]
    )
    assigned_volume = sum(volumes.values())
    balance_error = total_volume - assigned_volume - unassigned_volume
    return RiverCatchmentDelineationResult(
        schema_version="sds-river-catchment-delineation-v1",
        catchments=catchments,
        unassigned_source_cells=tuple(unassigned_cells),
        total_runoff_volume_m3=total_volume,
        assigned_runoff_volume_m3=assigned_volume,
        unassigned_runoff_volume_m3=unassigned_volume,
        balance_error_m3=balance_error,
    )
