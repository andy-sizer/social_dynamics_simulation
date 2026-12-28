"""Small, explicit environmental state and conservative soil-water updates.

The first V3 scenario uses cell-local water stores. This is intentionally a
transparent teaching/experiment mechanism, not a calibrated hydrology model.
All water depths are millimetres per cell; time-step interpretation is supplied
by the scenario runner.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from geography_world import RasterLayer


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
    water_balance_error_mm: float


def advance_water_step(
    state: EnvironmentalState,
    rainfall_mm: RasterLayer,
    *,
    infiltration_capacity_mm: float,
    soil_capacity_mm: float,
    surface_water_capacity_mm: float,
) -> WaterStepResult:
    """Apply rainfall, bounded infiltration and local surface overflow.

    For each valid cell:
        initial soil + initial surface + rainfall
        = final soil + final surface + runoff

    No-data in any required input leaves that cell no-data in all outputs.
    The function is pure: it returns a new state and never mutates its inputs.
    """
    if rainfall_mm.semantic != "rainfall" or rainfall_mm.unit != "mm":
        raise ValueError("rainfall layer must use semantic='rainfall' and unit='mm'")
    if rainfall_mm.shape != state.temperature_c.shape:
        raise ValueError("rainfall raster shape must match environmental state")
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
    max_balance_error = 0.0

    for row_index, rain_row in enumerate(rainfall_mm.values):
        soil_row: list[float | None] = []
        surface_row: list[float | None] = []
        infiltration_row: list[float | None] = []
        runoff_row: list[float | None] = []
        rainfall_row: list[float | None] = []
        for column_index, rain in enumerate(rain_row):
            soil = state.soil_moisture_mm.values[row_index][column_index]
            surface = state.surface_water_mm.values[row_index][column_index]
            temperature = state.temperature_c.values[row_index][column_index]
            if rain is None or soil is None or surface is None or temperature is None:
                soil_row.append(None)
                surface_row.append(None)
                infiltration_row.append(None)
                runoff_row.append(None)
                rainfall_row.append(None)
                continue
            rain_value = _validate_nonnegative(rain, "rainfall")
            available_soil_capacity = max(0.0, soil_limit - soil)
            infiltration = min(
                rain_value, infiltration_limit, available_soil_capacity
            )
            water_after_infiltration = surface + rain_value - infiltration
            runoff = max(0.0, water_after_infiltration - surface_limit)
            final_surface = water_after_infiltration - runoff
            final_soil = soil + infiltration
            balance_error = abs(
                soil + surface + rain_value - final_soil - final_surface - runoff
            )
            max_balance_error = max(max_balance_error, balance_error)
            soil_row.append(final_soil)
            surface_row.append(final_surface)
            infiltration_row.append(infiltration)
            runoff_row.append(runoff)
            rainfall_row.append(rain_value)
        new_soil.append(tuple(soil_row))
        new_surface.append(tuple(surface_row))
        infiltration_rows.append(tuple(infiltration_row))
        runoff_rows.append(tuple(runoff_row))
        rainfall_rows.append(tuple(rainfall_row))

    result_state = EnvironmentalState(
        temperature_c=state.temperature_c,
        soil_moisture_mm=RasterLayer(
            "soil_moisture", "soil_moisture", "mm", tuple(new_soil)
        ),
        surface_water_mm=RasterLayer(
            "surface_water", "surface_water", "mm", tuple(new_surface)
        ),
    )
    return WaterStepResult(
        state=result_state,
        rainfall_input_mm=tuple(rainfall_rows),
        infiltration_mm=tuple(infiltration_rows),
        runoff_mm=tuple(runoff_rows),
        water_balance_error_mm=max_balance_error,
    )
