"""Small, explicit environmental state and conservative soil-water updates.

The first V3 scenario uses cell-local water stores. This is intentionally a
transparent teaching/experiment mechanism, not a calibrated hydrology model.
All water depths are millimetres per cell; time-step interpretation is supplied
by the scenario runner.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from social_dynamics_simulation.geography.world import RasterLayer


def _validate_nonnegative(value: object, label: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError(f"{label} must be a finite non-negative number")
    return float(value)


@dataclass(frozen=True, slots=True)
class EnvironmentalState:
    """Environmental rasters sharing one grid shape and explicit units."""

    temperature_c: RasterLayer
    soil_moisture_mm: RasterLayer
    surface_water_mm: RasterLayer

    def __post_init__(self) -> None:
        layers = (
            (self.temperature_c, "temperature", "degC"),
            (self.soil_moisture_mm, "soil_moisture", "mm"),
            (self.surface_water_mm, "surface_water", "mm"),
        )
        shape = self.temperature_c.shape
        for layer, semantic, unit in layers:
            if layer.semantic != semantic or layer.unit != unit:
                raise ValueError(
                    f"{semantic} layer must declare semantic={semantic!r} "
                    f"and unit={unit!r}"
                )
            if layer.shape != shape:
                raise ValueError("environmental raster shapes must match")
        for row in self.soil_moisture_mm.values:
            for value in row:
                if value is not None:
                    _validate_nonnegative(value, "soil moisture")
        for row in self.surface_water_mm.values:
            for value in row:
                if value is not None:
                    _validate_nonnegative(value, "surface water")


@dataclass(frozen=True, slots=True)
class WaterStepResult:
    """One conservative cell-local water update, with auditable fluxes."""

    state: EnvironmentalState
    rainfall_input_mm: tuple[tuple[float | None, ...], ...]
    infiltration_mm: tuple[tuple[float | None, ...], ...]
    runoff_mm: tuple[tuple[float | None, ...], ...]
    evapotranspiration_mm: tuple[tuple[float | None, ...], ...]
    deep_percolation_mm: tuple[tuple[float | None, ...], ...]
    water_balance_error_mm: float


def _validate_forcing_layer(
    layer: RasterLayer | None,
    *,
    semantic: str,
    label: str,
    shape: tuple[int, int],
) -> RasterLayer | None:
    """Validate an optional per-interval water-loss demand raster."""
    if layer is None:
        return None
    if layer.semantic != semantic or layer.unit != "mm":
        raise ValueError(f"{label} layer must use semantic={semantic!r} and unit='mm'")
    if layer.shape != shape:
        raise ValueError(f"{label} raster shape must match environmental state")
    for row in layer.values:
        for value in row:
            if value is not None:
                _validate_nonnegative(value, label)
    return layer


def _validate_capacity_layer(
    layer: RasterLayer | None,
    *,
    semantic: str,
    label: str,
    shape: tuple[int, int],
) -> RasterLayer | None:
    """Validate an optional spatial soil-property raster."""
    if layer is None:
        return None
    if layer.semantic != semantic or layer.unit != "mm":
        raise ValueError(f"{label} layer must use semantic={semantic!r} and unit='mm'")
    if layer.shape != shape:
        raise ValueError(f"{label} raster shape must match environmental state")
    for row in layer.values:
        for value in row:
            if value is not None:
                _validate_nonnegative(value, label)
    return layer


def advance_water_step(
    state: EnvironmentalState,
    rainfall_mm: RasterLayer,
    *,
    infiltration_capacity_mm: float,
    soil_capacity_mm: float,
    surface_water_capacity_mm: float,
    evapotranspiration_demand_mm: RasterLayer | None = None,
    deep_percolation_demand_mm: RasterLayer | None = None,
    infiltration_capacity_by_cell_mm: RasterLayer | None = None,
    soil_capacity_by_cell_mm: RasterLayer | None = None,
) -> WaterStepResult:
    """Advance a conservative soil/surface bucket for one model interval.

    The deterministic operator order is: rainfall infiltration, surface overflow,
    soil evapotranspiration, then deep percolation. Potential ET and percolation
    are supplied as interval demand rasters; actual losses cannot exceed water
    available in the soil store. Deep percolation exits this modelled soil bucket
    and is not yet tracked in a groundwater store.

    For each valid cell:
        initial soil + initial surface + rainfall
        = final soil + final surface + runoff + actual ET + deep percolation

    No-data in a required input leaves that cell no-data in all outputs.
    The function is pure and never mutates its inputs.
    """
    if rainfall_mm.semantic != "rainfall" or rainfall_mm.unit != "mm":
        raise ValueError("rainfall layer must use semantic='rainfall' and unit='mm'")
    shape = state.temperature_c.shape
    if rainfall_mm.shape != shape:
        raise ValueError("rainfall raster shape must match environmental state")
    evapotranspiration_demand_mm = _validate_forcing_layer(
        evapotranspiration_demand_mm,
        semantic="evapotranspiration_demand",
        label="evapotranspiration demand",
        shape=shape,
    )
    deep_percolation_demand_mm = _validate_forcing_layer(
        deep_percolation_demand_mm,
        semantic="deep_percolation_demand",
        label="deep percolation demand",
        shape=shape,
    )
    infiltration_capacity_by_cell_mm = _validate_capacity_layer(
        infiltration_capacity_by_cell_mm,
        semantic="infiltration_capacity",
        label="infiltration capacity",
        shape=shape,
    )
    soil_capacity_by_cell_mm = _validate_capacity_layer(
        soil_capacity_by_cell_mm,
        semantic="soil_water_capacity",
        label="soil-water capacity",
        shape=shape,
    )
    infiltration_limit = _validate_nonnegative(
        infiltration_capacity_mm, "infiltration capacity"
    )
    soil_limit = _validate_nonnegative(soil_capacity_mm, "soil capacity")
    surface_limit = _validate_nonnegative(
        surface_water_capacity_mm, "surface-water capacity"
    )

    new_soil: list[tuple[float | None, ...]] = []
    new_surface: list[tuple[float | None, ...]] = []
    infiltration_rows: list[tuple[float | None, ...]] = []
    runoff_rows: list[tuple[float | None, ...]] = []
    rainfall_rows: list[tuple[float | None, ...]] = []
    evapotranspiration_rows: list[tuple[float | None, ...]] = []
    deep_percolation_rows: list[tuple[float | None, ...]] = []
    max_balance_error = 0.0

    for row_index, rain_row in enumerate(rainfall_mm.values):
        soil_row: list[float | None] = []
        surface_row: list[float | None] = []
        infiltration_row: list[float | None] = []
        runoff_row: list[float | None] = []
        rainfall_row: list[float | None] = []
        evapotranspiration_row: list[float | None] = []
        deep_percolation_row: list[float | None] = []
        for column_index, rain in enumerate(rain_row):
            soil = state.soil_moisture_mm.values[row_index][column_index]
            surface = state.surface_water_mm.values[row_index][column_index]
            temperature = state.temperature_c.values[row_index][column_index]
            et_demand = (
                0.0
                if evapotranspiration_demand_mm is None
                else evapotranspiration_demand_mm.values[row_index][column_index]
            )
            percolation_demand = (
                0.0
                if deep_percolation_demand_mm is None
                else deep_percolation_demand_mm.values[row_index][column_index]
            )
            cell_infiltration_capacity = (
                infiltration_limit
                if infiltration_capacity_by_cell_mm is None
                else infiltration_capacity_by_cell_mm.values[row_index][column_index]
            )
            cell_soil_capacity = (
                soil_limit
                if soil_capacity_by_cell_mm is None
                else soil_capacity_by_cell_mm.values[row_index][column_index]
            )
            if (
                rain is None
                or soil is None
                or surface is None
                or temperature is None
                or et_demand is None
                or percolation_demand is None
                or cell_infiltration_capacity is None
                or cell_soil_capacity is None
            ):
                soil_row.append(None)
                surface_row.append(None)
                infiltration_row.append(None)
                runoff_row.append(None)
                rainfall_row.append(None)
                evapotranspiration_row.append(None)
                deep_percolation_row.append(None)
                continue
            rain_value = _validate_nonnegative(rain, "rainfall")
            cell_infiltration_limit = _validate_nonnegative(
                cell_infiltration_capacity, "infiltration capacity"
            )
            cell_soil_limit = _validate_nonnegative(
                cell_soil_capacity, "soil-water capacity"
            )
            et_value = _validate_nonnegative(et_demand, "evapotranspiration demand")
            percolation_value = _validate_nonnegative(
                percolation_demand, "deep percolation demand"
            )
            available_soil_capacity = max(0.0, cell_soil_limit - soil)
            infiltration = min(
                rain_value, cell_infiltration_limit, available_soil_capacity
            )
            water_after_infiltration = surface + rain_value - infiltration
            runoff = max(0.0, water_after_infiltration - surface_limit)
            final_surface = water_after_infiltration - runoff

            soil_after_infiltration = soil + infiltration
            actual_et = min(soil_after_infiltration, et_value)
            soil_after_et = soil_after_infiltration - actual_et
            actual_percolation = min(soil_after_et, percolation_value)
            final_soil = soil_after_et - actual_percolation

            balance_error = abs(
                soil
                + surface
                + rain_value
                - final_soil
                - final_surface
                - runoff
                - actual_et
                - actual_percolation
            )
            max_balance_error = max(max_balance_error, balance_error)
            soil_row.append(final_soil)
            surface_row.append(final_surface)
            infiltration_row.append(infiltration)
            runoff_row.append(runoff)
            rainfall_row.append(rain_value)
            evapotranspiration_row.append(actual_et)
            deep_percolation_row.append(actual_percolation)
        new_soil.append(tuple(soil_row))
        new_surface.append(tuple(surface_row))
        infiltration_rows.append(tuple(infiltration_row))
        runoff_rows.append(tuple(runoff_row))
        rainfall_rows.append(tuple(rainfall_row))
        evapotranspiration_rows.append(tuple(evapotranspiration_row))
        deep_percolation_rows.append(tuple(deep_percolation_row))

    result_state = EnvironmentalState(
        temperature_c=state.temperature_c,
        soil_moisture_mm=RasterLayer(
            "soil_moisture",
            "soil_moisture",
            "mm",
            tuple(new_soil),
            state.soil_moisture_mm.provenance,
        ),
        surface_water_mm=RasterLayer(
            "surface_water",
            "surface_water",
            "mm",
            tuple(new_surface),
            state.surface_water_mm.provenance,
        ),
    )
    return WaterStepResult(
        state=result_state,
        rainfall_input_mm=tuple(rainfall_rows),
        infiltration_mm=tuple(infiltration_rows),
        runoff_mm=tuple(runoff_rows),
        evapotranspiration_mm=tuple(evapotranspiration_rows),
        deep_percolation_mm=tuple(deep_percolation_rows),
        water_balance_error_mm=max_balance_error,
    )
