"""HydroRIVERS reference-network adapter for canonical SDS grids.

The adapter consumes already-decoded line coordinates in the local metric
coordinate system of a GridSpec. File decoding, CRS transformation and clipping
remain explicit responsibilities of the source-specific ingestion workflow.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from social_dynamics_simulation.geography.provenance import GeographicSourceMetadata
from social_dynamics_simulation.geography.world import Cell, GeographicFeature, GridSpec


@dataclass(frozen=True, slots=True)
class HydroRiversReach:
    """One decoded HydroRIVERS reach with its documented network attributes."""

    reach_id: str
    downstream_reach_id: str | None
    main_river_id: str
    coordinates_m: tuple[tuple[float, float], ...]
    length_km: float
    catchment_area_km2: float
    upstream_area_km2: float
    average_discharge_m3_s: float
    strahler_order: int
    endorheic: bool

    def __post_init__(self) -> None:
        for name, value in (
            ("reach_id", self.reach_id),
            ("main_river_id", self.main_river_id),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if self.downstream_reach_id is not None and (
            not isinstance(self.downstream_reach_id, str)
            or not self.downstream_reach_id.strip()
        ):
            raise ValueError("downstream_reach_id must be a non-empty string or None")
        if not isinstance(self.coordinates_m, tuple) or len(self.coordinates_m) < 2:
            raise ValueError("coordinates_m must contain at least two points")
        for point in self.coordinates_m:
            if (
                not isinstance(point, tuple)
                or len(point) != 2
                or any(
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                    for value in point
                )
            ):
                raise ValueError("reach coordinates must be finite metric pairs")
        for name, value in (
            ("length_km", self.length_km),
            ("catchment_area_km2", self.catchment_area_km2),
            ("upstream_area_km2", self.upstream_area_km2),
            ("average_discharge_m3_s", self.average_discharge_m3_s),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value < 0
            ):
                raise ValueError(f"{name} must be finite and non-negative")
        if type(self.strahler_order) is not int or self.strahler_order < 0:
            raise ValueError("strahler_order must be a non-negative integer")
        if type(self.endorheic) is not bool:
            raise ValueError("endorheic must be a boolean")


@dataclass(frozen=True, slots=True)
class MappedHydroRiversReach:
    """A HydroRIVERS reach represented on the canonical SDS grid."""

    reach_id: str
    downstream_reach_id: str | None
    main_river_id: str
    feature: GeographicFeature
    length_km: float
    catchment_area_km2: float
    upstream_area_km2: float
    average_discharge_m3_s: float
    strahler_order: int
    endorheic: bool


@dataclass(frozen=True, slots=True)
class HydroRiversGridImport:
    """Mapped local reference reaches plus explicit out-of-window omissions."""

    provenance: GeographicSourceMetadata
    grid: GridSpec
    reaches: tuple[MappedHydroRiversReach, ...]
    omitted_reach_ids: tuple[str, ...]

    @property
    def reference_cells(self) -> frozenset[Cell]:
        """Return the unique canonical cells occupied by mapped reference lines."""
        return frozenset(cell for reach in self.reaches for cell in reach.feature.cells)


@dataclass(frozen=True, slots=True)
class HydroRiversD8Comparison:
    """Spatial agreement diagnostics; not a hydrological accuracy score."""

    reference_cell_count: int
    d8_candidate_cell_count: int
    matched_reference_cell_count: int
    matched_d8_candidate_cell_count: int
    tolerance_m: float
    reference_coverage_fraction: float
    d8_candidate_coverage_fraction: float


def _line_cells(
    coordinates: tuple[tuple[float, float], ...], grid: GridSpec
) -> tuple[Cell, ...]:
    """Sample a clipped metric line densely enough to avoid skipped grid cells."""
    cells: list[Cell] = []
    step_m = grid.cell_size_m / 2.0
    for start, end in zip(coordinates, coordinates[1:], strict=False):
        x0, y0 = start
        x1, y1 = end
        distance = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, math.ceil(distance / step_m))
        for index in range(steps + 1):
            fraction = index / steps
            x = x0 + (x1 - x0) * fraction
            y = y0 + (y1 - y0) * fraction
            column = math.floor(x / grid.cell_size_m)
            row = math.floor(y / grid.cell_size_m)
            cell = (row, column)
            if grid.contains(cell) and (not cells or cells[-1] != cell):
                if cells:
                    previous = cells[-1]
                    if max(abs(row - previous[0]), abs(column - previous[1])) > 1:
                        raise ValueError(
                            "line sampling produced a discontinuous grid path"
                        )
                cells.append(cell)
    return tuple(cells)


def map_hydrorivers_reaches_to_grid(
    reaches: tuple[HydroRiversReach, ...],
    grid: GridSpec,
    provenance: GeographicSourceMetadata,
) -> HydroRiversGridImport:
    """Map decoded, clipped, projected HydroRIVERS lines onto an SDS grid.

    Coordinates must already be in local metric metres relative to the
    GridSpec origin. Reaches wholly outside the grid are reported as omitted.
    Downstream IDs are retained even when their target reach lies outside the
    current clipped window; no artificial terminal links are inferred.
    """
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(provenance, GeographicSourceMetadata):
        raise TypeError("provenance must be GeographicSourceMetadata")
    if provenance.source_semantic != "river_network":
        raise ValueError("provenance source_semantic must be 'river_network'")
    if provenance.representation_kind != "vector_line_network":
        raise ValueError("provenance representation_kind must be 'vector_line_network'")
    if not isinstance(reaches, tuple):
        raise TypeError("reaches must be a tuple")
    ids: set[str] = set()
    mapped: list[MappedHydroRiversReach] = []
    omitted: list[str] = []
    for reach in reaches:
        if not isinstance(reach, HydroRiversReach):
            raise TypeError("reaches must contain HydroRiversReach values")
        if reach.reach_id in ids:
            raise ValueError("reach IDs must be unique")
        ids.add(reach.reach_id)
        cells = _line_cells(reach.coordinates_m, grid)
        if not cells:
            omitted.append(reach.reach_id)
            continue
        mapped.append(
            MappedHydroRiversReach(
                reach_id=reach.reach_id,
                downstream_reach_id=reach.downstream_reach_id,
                main_river_id=reach.main_river_id,
                feature=GeographicFeature(
                    feature_id=f"hydrorivers-{reach.reach_id}",
                    feature_type="river_reach",
                    cells=cells,
                ),
                length_km=reach.length_km,
                catchment_area_km2=reach.catchment_area_km2,
                upstream_area_km2=reach.upstream_area_km2,
                average_discharge_m3_s=reach.average_discharge_m3_s,
                strahler_order=reach.strahler_order,
                endorheic=reach.endorheic,
            )
        )
    return HydroRiversGridImport(
        provenance=provenance,
        grid=grid,
        reaches=tuple(mapped),
        omitted_reach_ids=tuple(omitted),
    )


def compare_hydrorivers_with_d8_candidates(
    reference_cells: frozenset[Cell],
    d8_candidate_cells: frozenset[Cell],
    grid: GridSpec,
    *,
    tolerance_m: float,
) -> HydroRiversD8Comparison:
    """Compare two mapped line-cell sets using symmetric nearest-cell tolerance.

    The result measures spatial proximity only. It does not establish that
    either network is hydrologically correct or that source thresholds match.
    """
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(reference_cells, frozenset) or not isinstance(
        d8_candidate_cells, frozenset
    ):
        raise TypeError("cell collections must be frozensets")
    for cells in (reference_cells, d8_candidate_cells):
        if any(not grid.contains(cell) for cell in cells):
            raise ValueError("network cells must lie inside the comparison grid")
    if (
        isinstance(tolerance_m, bool)
        or not isinstance(tolerance_m, (int, float))
        or not math.isfinite(tolerance_m)
        or tolerance_m < 0
    ):
        raise ValueError("tolerance_m must be finite and non-negative")

    def count_matched(source: frozenset[Cell], target: frozenset[Cell]) -> int:
        if not source or not target:
            return 0
        bucket_size = max(1, math.ceil(tolerance_m / grid.cell_size_m))
        buckets: dict[tuple[int, int], list[Cell]] = {}
        for target_row, target_column in target:
            key = (target_row // bucket_size, target_column // bucket_size)
            buckets.setdefault(key, []).append((target_row, target_column))
        matched = 0
        for row, column in source:
            bucket_row = row // bucket_size
            bucket_column = column // bucket_size
            found = False
            for nearby_row in range(bucket_row - 1, bucket_row + 2):
                for nearby_column in range(bucket_column - 1, bucket_column + 2):
                    for other_row, other_column in buckets.get(
                        (nearby_row, nearby_column), ()
                    ):
                        if (
                            math.hypot(row - other_row, column - other_column)
                            * grid.cell_size_m
                            <= tolerance_m
                        ):
                            found = True
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                matched += 1
        return matched

    reference_matches = count_matched(reference_cells, d8_candidate_cells)
    d8_matches = count_matched(d8_candidate_cells, reference_cells)
    return HydroRiversD8Comparison(
        reference_cell_count=len(reference_cells),
        d8_candidate_cell_count=len(d8_candidate_cells),
        matched_reference_cell_count=reference_matches,
        matched_d8_candidate_cell_count=d8_matches,
        tolerance_m=float(tolerance_m),
        reference_coverage_fraction=(
            reference_matches / len(reference_cells) if reference_cells else 0.0
        ),
        d8_candidate_coverage_fraction=(
            d8_matches / len(d8_candidate_cells) if d8_candidate_cells else 0.0
        ),
    )
