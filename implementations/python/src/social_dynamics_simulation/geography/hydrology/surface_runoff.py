"""Conservative D8 surface-runoff routing on the canonical regular grid.

This is a deliberately small first routing mechanism, not a calibrated
hydrological model. Flow follows the steepest strictly lower valid neighbour.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from geography_world import Cell, RasterLayer


@dataclass(frozen=True, slots=True)
class SurfaceRunoffRoutingResult:
    """Immutable routing outputs and explicit water-volume accounting."""

    schema_version: str
    retained_surface_water: RasterLayer
    accumulated_volume_m3: tuple[tuple[float | None, ...], ...]
    downstream_cells: tuple[tuple[Cell | None, ...], ...]
    sink_cells: tuple[Cell, ...]
    outlet_cells: tuple[Cell, ...]
    input_volume_m3: float
    retained_volume_m3: float
    outlet_volume_m3: float
    balance_error_m3: float

    def __post_init__(self) -> None:
        if self.schema_version != "sds-surface-runoff-routing-v1":
            raise ValueError("unsupported surface-runoff routing schema")
        if self.retained_surface_water.semantic != "retained_surface_water":
            raise ValueError("retained water layer has an invalid semantic")
        if self.retained_surface_water.unit != "mm":
            raise ValueError("retained water layer must use millimetres")
        shape = self.retained_surface_water.shape
        if (
            len(self.accumulated_volume_m3) != shape[0]
            or len(self.downstream_cells) != shape[0]
            or any(len(row) != shape[1] for row in self.accumulated_volume_m3)
            or any(len(row) != shape[1] for row in self.downstream_cells)
        ):
            raise ValueError("routing output dimensions must match")
        for label, value in (
            ("input_volume_m3", self.input_volume_m3),
            ("retained_volume_m3", self.retained_volume_m3),
            ("outlet_volume_m3", self.outlet_volume_m3),
            ("balance_error_m3", self.balance_error_m3),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{label} must be finite")
        if (
            min(
                self.input_volume_m3,
                self.retained_volume_m3,
                self.outlet_volume_m3,
            )
            < 0
        ):
            raise ValueError("routing volumes must be non-negative")
        tolerance = max(1e-12, self.input_volume_m3 * 1e-12)
        if abs(self.balance_error_m3) > tolerance:
            raise ValueError("surface-runoff routing water balance does not close")


def route_surface_runoff(
    elevation: RasterLayer,
    runoff: RasterLayer,
    *,
    cell_size_m: float,
    boundary_cells_are_outlets: bool = False,
) -> SurfaceRunoffRoutingResult:
    """Route runoff to the steepest lower D8 neighbour and account for all water.

    Runoff is a depth in millimetres per cell. It is converted to volume using
    the regular cell area. Interior local minima retain water; when the
    explicit boundary-outlet policy is enabled, water reaching any boundary
    cell leaves the model domain. No-data cells are barriers and remain null.
    """
    if elevation.semantic != "elevation" or elevation.unit != "m":
        raise ValueError("elevation must have semantic 'elevation' and unit 'm'")
    if runoff.semantic != "runoff" or runoff.unit != "mm":
        raise ValueError("runoff must have semantic 'runoff' and unit 'mm'")
    if elevation.shape != runoff.shape:
        raise ValueError("elevation and runoff dimensions must match")
    if (
        isinstance(cell_size_m, bool)
        or not isinstance(cell_size_m, (int, float))
        or not math.isfinite(cell_size_m)
        or cell_size_m <= 0
    ):
        raise ValueError("cell_size_m must be finite and positive")
    if type(boundary_cells_are_outlets) is not bool:
        raise ValueError("boundary_cells_are_outlets must be a boolean")

    rows, columns = elevation.shape
    area_m2 = cell_size_m * cell_size_m
    valid_cells: list[Cell] = []
    local_volume: dict[Cell, float] = {}
    downstream: list[list[Cell | None]] = [
        [None for _ in range(columns)] for _ in range(rows)
    ]

    for row in range(rows):
        for column in range(columns):
            height = elevation.values[row][column]
            depth = runoff.values[row][column]
            if height is None:
                if depth is not None:
                    raise ValueError("runoff must be null where elevation is no-data")
                continue
            if depth is None:
                continue
            if depth < 0:
                raise ValueError("runoff depth must be non-negative")
            cell = (row, column)
            valid_cells.append(cell)
            local_volume[cell] = depth / 1000.0 * area_m2

    for row, column in valid_cells:
        on_boundary = (
            row == 0 or column == 0 or row == rows - 1 or column == columns - 1
        )
        if boundary_cells_are_outlets and on_boundary:
            continue
        height = elevation.values[row][column]
        best_gradient = 0.0
        best_cell: Cell | None = None
        for neighbour_row in range(max(0, row - 1), min(rows, row + 2)):
            for neighbour_column in range(max(0, column - 1), min(columns, column + 2)):
                if (neighbour_row, neighbour_column) == (row, column):
                    continue
                neighbour_height = elevation.values[neighbour_row][neighbour_column]
                neighbour_depth = runoff.values[neighbour_row][neighbour_column]
                if neighbour_height is None or neighbour_depth is None:
                    continue
                distance_m = cell_size_m * math.hypot(
                    neighbour_row - row, neighbour_column - column
                )
                gradient = (height - neighbour_height) / distance_m
                if gradient > best_gradient:
                    best_gradient = gradient
                    best_cell = (neighbour_row, neighbour_column)
        downstream[row][column] = best_cell

    accumulated = dict(local_volume)
    flow_grid: list[list[float | None]] = [
        [None for _ in range(columns)] for _ in range(rows)
    ]
    retained_grid: list[list[float | None]] = [
        [
            None if runoff.values[row][column] is None else 0.0
            for column in range(columns)
        ]
        for row in range(rows)
    ]
    sinks: list[Cell] = []
    outlets: list[Cell] = []
    retained_volume_m3 = 0.0
    outlet_volume_m3 = 0.0

    # Strictly descending flow edges make this elevation order acyclic.
    processing_order = sorted(
        valid_cells,
        key=lambda cell: (-elevation.values[cell[0]][cell[1]], cell[0], cell[1]),
    )
    for row, column in processing_order:
        cell = (row, column)
        total_volume = accumulated[cell]
        flow_grid[row][column] = total_volume
        on_boundary = (
            row == 0 or column == 0 or row == rows - 1 or column == columns - 1
        )
        if boundary_cells_are_outlets and on_boundary:
            outlet_volume_m3 += total_volume
            outlets.append(cell)
            continue
        target = downstream[row][column]
        if target is not None:
            accumulated[target] += total_volume
        else:
            retained_grid[row][column] = total_volume / area_m2 * 1000.0
            retained_volume_m3 += total_volume
            sinks.append(cell)

    input_volume_m3 = sum(local_volume.values())
    balance_error_m3 = input_volume_m3 - retained_volume_m3 - outlet_volume_m3
    retained_layer = RasterLayer(
        layer_id="retained_surface_water",
        semantic="retained_surface_water",
        unit="mm",
        values=tuple(tuple(row) for row in retained_grid),
    )
    return SurfaceRunoffRoutingResult(
        schema_version="sds-surface-runoff-routing-v1",
        retained_surface_water=retained_layer,
        accumulated_volume_m3=tuple(tuple(row) for row in flow_grid),
        downstream_cells=tuple(tuple(row) for row in downstream),
        sink_cells=tuple(sinks),
        outlet_cells=tuple(outlets),
        input_volume_m3=input_volume_m3,
        retained_volume_m3=retained_volume_m3,
        outlet_volume_m3=outlet_volume_m3,
        balance_error_m3=balance_error_m3,
    )
