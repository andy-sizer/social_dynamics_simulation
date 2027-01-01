"""Canonical, dependency-free in-memory geography for the first V3 scenario.

This module deliberately implements only the small regular-grid foundation.
It is an SDS-owned model representation, not a GIS file reader or a
hydrological model. Imported and generated data must eventually adapt to the
same World contract.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TypeAlias

from .provenance import GeographicSourceMetadata

Cell: TypeAlias = tuple[int, int]
RasterValues: TypeAlias = tuple[tuple[float | None, ...], ...]


@dataclass(frozen=True, slots=True)
class GridSpec:
    """Regular grid geometry in local model coordinates measured in metres."""

    rows: int
    columns: int
    cell_size_m: float
    origin_x_m: float = 0.0
    origin_y_m: float = 0.0
    crs: str | None = None

    def __post_init__(self) -> None:
        if type(self.rows) is not int or self.rows < 1:
            raise ValueError("rows must be a positive integer")
        if type(self.columns) is not int or self.columns < 1:
            raise ValueError("columns must be a positive integer")
        if (
            isinstance(self.cell_size_m, bool)
            or not isinstance(self.cell_size_m, (int, float))
            or not math.isfinite(self.cell_size_m)
            or self.cell_size_m <= 0
        ):
            raise ValueError("cell_size_m must be a finite positive number")
        if self.crs is not None and (
            not isinstance(self.crs, str) or not self.crs.strip()
        ):
            raise ValueError("crs must be a non-empty string or None")
        for name, value in (
            ("origin_x_m", self.origin_x_m),
            ("origin_y_m", self.origin_y_m),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{name} must be a finite number")

    def contains(self, cell: Cell) -> bool:
        """Return whether a row/column index lies inside this grid."""
        row, column = cell
        return 0 <= row < self.rows and 0 <= column < self.columns

    def cell_centre(self, cell: Cell) -> tuple[float, float]:
        """Return the centre coordinate of a valid cell in model metres."""
        if not self.contains(cell):
            raise IndexError("cell lies outside the grid")
        row, column = cell
        return (
            self.origin_x_m + (column + 0.5) * self.cell_size_m,
            self.origin_y_m + (row + 0.5) * self.cell_size_m,
        )


@dataclass(frozen=True, slots=True)
class RasterLayer:
    """A typed scalar grid with explicit units and nullable no-data cells."""

    layer_id: str
    semantic: str
    unit: str
    values: RasterValues
    provenance: GeographicSourceMetadata | None = None

    def __post_init__(self) -> None:
        for name, value in (
            ("layer_id", self.layer_id),
            ("semantic", self.semantic),
            ("unit", self.unit),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if self.provenance is not None and not isinstance(
            self.provenance, GeographicSourceMetadata
        ):
            raise TypeError("provenance must be GeographicSourceMetadata or None")
        if not isinstance(self.values, tuple) or not self.values:
            raise ValueError("values must be a non-empty tuple of rows")
        width: int | None = None
        for row in self.values:
            if not isinstance(row, tuple) or not row:
                raise ValueError("each raster row must be a non-empty tuple")
            if width is None:
                width = len(row)
            elif len(row) != width:
                raise ValueError("raster rows must have equal lengths")
            for value in row:
                if value is not None and (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                ):
                    raise ValueError("raster values must be finite numbers or None")

    @property
    def shape(self) -> tuple[int, int]:
        return len(self.values), len(self.values[0])

    def sample(self, cell: Cell) -> float | None:
        """Sample a cell by exact row/column index; None remains no-data."""
        row, column = cell
        if not (0 <= row < len(self.values) and 0 <= column < len(self.values[0])):
            raise IndexError("cell lies outside the raster")
        return self.values[row][column]


@dataclass(frozen=True, slots=True)
class GeographicFeature:
    """A stable-ID feature represented by an ordered sequence of grid cells."""

    feature_id: str
    feature_type: str
    cells: tuple[Cell, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.feature_id, str) or not self.feature_id.strip():
            raise ValueError("feature_id must be a non-empty string")
        if not isinstance(self.feature_type, str) or not self.feature_type.strip():
            raise ValueError("feature_type must be a non-empty string")
        if not isinstance(self.cells, tuple) or not self.cells:
            raise ValueError("feature cells must be a non-empty tuple")
        if any(
            not isinstance(cell, tuple)
            or len(cell) != 2
            or any(type(index) is not int for index in cell)
            for cell in self.cells
        ):
            raise ValueError("feature cells must contain integer row/column pairs")


@dataclass(frozen=True, slots=True)
class World:
    """Canonical small-world container for raster and vector-like features."""

    world_id: str
    grid: GridSpec
    elevation: RasterLayer
    features: tuple[GeographicFeature, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.world_id, str) or not self.world_id.strip():
            raise ValueError("world_id must be a non-empty string")
        if self.elevation.semantic != "elevation":
            raise ValueError("elevation layer semantic must be 'elevation'")
        if self.elevation.unit != "m":
            raise ValueError("elevation layer unit must be metres ('m')")
        if self.elevation.shape != (self.grid.rows, self.grid.columns):
            raise ValueError("elevation raster shape must match the world grid")
        if not isinstance(self.features, tuple):
            raise ValueError("features must be a tuple")
        feature_ids: set[str] = set()
        for feature in self.features:
            if not isinstance(feature, GeographicFeature):
                raise TypeError("features must contain GeographicFeature values")
            if feature.feature_id in feature_ids:
                raise ValueError("feature IDs must be unique within a world")
            if any(not self.grid.contains(cell) for cell in feature.cells):
                raise ValueError("feature contains a cell outside the world grid")
            feature_ids.add(feature.feature_id)


def build_demo_world(*, world_id: str = "demo-valley-v1") -> World:
    """Build a deterministic valley, river, lake and upland terrain fixture."""
    grid = GridSpec(rows=9, columns=12, cell_size_m=100.0)
    rows: list[tuple[float, ...]] = []
    for row in range(grid.rows):
        values = []
        for column in range(grid.columns):
            distance_from_valley = abs(column - 5.5)
            north_south_rise = abs(row - 4) * 2.5
            elevation = (
                18.0
                + distance_from_valley * 8.0
                + north_south_rise
                + (2.0 if column >= 9 else 0.0)
            )
            values.append(elevation)
        rows.append(tuple(values))
    elevation = RasterLayer(
        layer_id="elevation",
        semantic="elevation",
        unit="m",
        values=tuple(rows),
    )
    river = GeographicFeature(
        feature_id="river-main",
        feature_type="river",
        cells=tuple((row, 5) for row in range(grid.rows)),
    )
    lake = GeographicFeature(
        feature_id="lake-north",
        feature_type="lake",
        cells=((1, 3), (1, 4), (2, 3), (2, 4)),
    )
    return World(
        world_id=world_id,
        grid=grid,
        elevation=elevation,
        features=(river, lake),
    )


def build_demo_river_floodplain_world(
    *, world_id: str = "demo-river-floodplain-v1"
) -> World:
    """Build a synthetic valley fixture with low floodplain benches.

    The benches are deliberately lowered relative to the generic demo valley so
    that the channel bankfull stage can meet adjacent floodplain ground. This is
    a deterministic integration fixture, not a measured or calibrated terrain.
    """
    base = build_demo_world(world_id=world_id)
    values = [list(row) for row in base.elevation.values]
    west_cells = ((3, 4), (4, 4), (5, 4))
    east_cells = ((3, 7), (4, 7), (5, 7))
    for row, column in west_cells + east_cells:
        values[row][column] = 22.75 + 0.25 * abs(row - 4)
    elevation = RasterLayer(
        "elevation", "elevation", "m", tuple(tuple(row) for row in values)
    )
    features = base.features + (
        GeographicFeature("floodplain-west", "floodplain", west_cells),
        GeographicFeature("floodplain-east", "floodplain", east_cells),
    )
    return World(world_id, base.grid, elevation, features)
