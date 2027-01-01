"""Hourly ERA5 forcing experiment executed by the V3 fixed-step runtime.

This experiment replays observed meteorological fields on a projected model
grid. Dataset 1 contains no precipitation, so the runner updates temperature
and exposes wind/pressure layers without inventing rainfall or hydrological
responses.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from social_dynamics_simulation.core.process_contracts import (
    SchedulerNeutralProcessContext,
)
from social_dynamics_simulation.environment.observations.era5 import (
    ERA5Dataset,
    ERA5Observation,
)
from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer
from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
    build_fixed_step_registration,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)

_FIELD_METADATA = {
    "u10": ("eastward_wind_10m", "m/s"),
    "v10": ("northward_wind_10m", "m/s"),
    "msl": ("mean_sea_level_pressure", "Pa"),
    "sp": ("surface_pressure", "Pa"),
    "t2m": ("temperature", "degC"),
    "d2m": ("dewpoint_temperature", "degC"),
    "sst": ("sea_surface_temperature", "degC"),
}


@dataclass(frozen=True, slots=True)
class ERA5MultiHourPlan:
    """A contiguous, hourly window from a validated ERA5 dataset."""

    start_index: int
    duration_hours: int
    rng_seed: int = 42

    def __post_init__(self) -> None:
        if type(self.start_index) is not int or self.start_index < 0:
            raise ValueError("start_index must be a non-negative integer")
        if type(self.duration_hours) is not int or self.duration_hours < 1:
            raise ValueError("duration_hours must be a positive integer")
        if type(self.rng_seed) is not int or not 0 <= self.rng_seed < (1 << 128):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")


@dataclass(frozen=True, slots=True)
class ERA5MultiHourFrame:
    """One completed hourly forcing update on the experiment grid."""

    tick: int
    timestamp_utc: datetime
    environmental_state: EnvironmentalState
    meteorological_layers: tuple[RasterLayer, ...]

    def __post_init__(self) -> None:
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("tick must be a non-negative integer")
        if (
            self.timestamp_utc.tzinfo is None
            or self.timestamp_utc.utcoffset() is None
        ):
            raise ValueError("timestamp_utc must be timezone-aware")
        if not self.meteorological_layers:
            raise ValueError("meteorological_layers must not be empty")
        if self.environmental_state.temperature_c not in self.meteorological_layers:
            raise ValueError("temperature state must be one of the forcing layers")

    def layer(self, semantic: str) -> RasterLayer:
        """Return the first meteorological layer with the requested semantic."""
        for layer in self.meteorological_layers:
            if layer.semantic == semantic:
                return layer
        raise KeyError(semantic)


@dataclass(frozen=True, slots=True)
class ERA5MultiHourResult:
    """Immutable result of a completed hourly ERA5 replay."""

    run_id: str
    plan: ERA5MultiHourPlan
    frames: tuple[ERA5MultiHourFrame, ...]

    def __post_init__(self) -> None:
        if not self.run_id:
            raise ValueError("run_id must be non-empty")
        if len(self.frames) != self.plan.duration_hours:
            raise ValueError("frame count must equal plan duration_hours")
        if tuple(frame.tick for frame in self.frames) != tuple(
            range(self.plan.duration_hours)
        ):
            raise ValueError("frames must contain every consecutive hourly tick")

    @property
    def final_frame(self) -> ERA5MultiHourFrame:
        return self.frames[-1]


def _source_metadata(
    observation: ERA5Observation, semantic: str
) -> GeographicSourceMetadata:
    latitudes = observation.latitude_degrees_north
    longitudes = observation.longitude_degrees_east
    return GeographicSourceMetadata(
        source_id="era5-haiyan-dataset1",
        provider="ECMWF",
        dataset="ERA5 hourly single-level operational instantaneous fields",
        product_version="ERA5",
        source_reference="https://doi.org/10.24381/cds.adbb2d47",
        licence_id="Copernicus Climate Change Service licence",
        attribution=(
            "Contains modified Copernicus Climate Change Service information"
        ),
        source_checksum_sha256=observation.source_sha256,
        source_crs="EPSG:4326",
        source_extent=(
            min(longitudes),
            min(latitudes),
            max(longitudes),
            max(latitudes),
        ),
        source_resolution=(
            abs(longitudes[1] - longitudes[0]),
            abs(latitudes[1] - latitudes[0]),
        ),
        source_nodata_encoding="NaN",
        source_semantic=semantic,
        representation_kind="regular_latitude_longitude_grid",
        acquired_at="2026-12-31T00:00:00Z",
        vertical_reference_status="not_applicable",
        transformations=(
            GeographicTransformation(
                operation="nearest-neighbour remapping to model grid",
                software="Social Dynamics Simulation ERA5 adapter",
                software_version="3.0.8",
                parameters=(("model_crs", "provided by experiment"),),
            ),
        ),
    )


def _mapped_layers(
    observation: ERA5Observation,
    grid: GridSpec,
    source_indices: tuple[tuple[tuple[int, int] | None, ...], ...],
) -> tuple[RasterLayer, ...]:
    layers = [
        observation.to_raster_layer(
            field,
            grid,
            _source_metadata(observation, semantic),
            source_cell_indices=source_indices,
        )
        for field, (semantic, _) in _FIELD_METADATA.items()
    ]
    speed_rows = []
    for row in source_indices:
        speed_row = []
        for cell in row:
            if cell is None:
                speed_row.append(None)
            else:
                source_row, source_column = cell
                speed = float(
                    observation.wind_speed_10m_ms[source_row, source_column]
                )
                speed_row.append(speed)
        speed_rows.append(tuple(speed_row))
    layers.append(
        RasterLayer(
            f"era5-wind-speed-{observation.timestamp_utc:%Y%m%dT%H%M%SZ}",
            "wind_speed_10m",
            "m/s",
            tuple(speed_rows),
        )
    )
    return tuple(layers)


class ERA5MultiHourForcingProcess:
    """Recurring process that applies one observed ERA5 hour per activation."""

    name = "era5_hourly_meteorological_forcing"
    stage = 20
    process_protocol_version = "sds-recurring-process-v1"
    state_schema_version = "era5-multihour-forcing-v1"

    def __init__(
        self,
        dataset: ERA5Dataset,
        grid: GridSpec,
        *,
        model_crs: str,
        start_index: int,
    ) -> None:
        if not isinstance(dataset, ERA5Dataset):
            raise TypeError("dataset must be an ERA5Dataset")
        if not isinstance(grid, GridSpec):
            raise TypeError("grid must be a GridSpec")
        if type(start_index) is not int or not 0 <= start_index < len(
            dataset.timestamps_utc
        ):
            raise ValueError("start_index lies outside the ERA5 dataset")
        self.dataset = dataset
        self.grid = grid
        self.start_index = start_index
        self.source_indices = dataset.observation_at(
            start_index
        ).source_cell_index_map(grid, model_crs=model_crs)
        first = dataset.observation_at(start_index)
        first_layers = _mapped_layers(first, grid, self.source_indices)
        temperature = next(
            layer for layer in first_layers if layer.semantic == "temperature"
        )
        mask = temperature.values
        self.environmental_state = EnvironmentalState(
            temperature_c=temperature,
            soil_moisture_mm=RasterLayer(
                "soil-moisture-initial",
                "soil_moisture",
                "mm",
                tuple(
                    tuple(None if value is None else 0.0 for value in row)
                    for row in mask
                ),
            ),
            surface_water_mm=RasterLayer(
                "surface-water-initial",
                "surface_water",
                "mm",
                tuple(
                    tuple(None if value is None else 0.0 for value in row)
                    for row in mask
                ),
            ),
        )
        self._initial_environmental_state = self.environmental_state
        self.last_tick: int | None = None
        self.current_frame: ERA5MultiHourFrame | None = None

    def step(self, context: SchedulerNeutralProcessContext) -> None:
        """Apply the observation corresponding to this zero-based model tick."""
        expected_tick = 0 if self.last_tick is None else self.last_tick + 1
        if context.tick != expected_tick:
            raise ValueError("ERA5 forcing process ticks must be consecutive")
        source_index = self.start_index + context.tick
        if source_index >= len(self.dataset.timestamps_utc):
            raise ValueError("ERA5 forcing schedule exhausted its source dataset")
        observation = self.dataset.observation_at(source_index)
        layers = _mapped_layers(observation, self.grid, self.source_indices)
        temperature = next(
            layer for layer in layers if layer.semantic == "temperature"
        )
        self.environmental_state = EnvironmentalState(
            temperature_c=temperature,
            soil_moisture_mm=self.environmental_state.soil_moisture_mm,
            surface_water_mm=self.environmental_state.surface_water_mm,
        )
        self.current_frame = ERA5MultiHourFrame(
            tick=context.tick,
            timestamp_utc=observation.timestamp_utc,
            environmental_state=self.environmental_state,
            meteorological_layers=layers,
        )
        self.last_tick = context.tick

    def export_state(self) -> dict[str, object]:
        """Export the current cursor for scheduler checkpoint support."""
        return {
            "schema_version": self.state_schema_version,
            "last_tick": self.last_tick,
        }

    def import_state(self, state: object) -> None:
        """Restore the cursor; replay reconstructs the current forcing frame."""
        if not isinstance(state, dict) or set(state) != {
            "schema_version",
            "last_tick",
        }:
            raise ValueError("ERA5 forcing checkpoint fields are invalid")
        if state["schema_version"] != self.state_schema_version:
            raise ValueError("unsupported ERA5 forcing checkpoint schema")
        last_tick = state["last_tick"]
        if last_tick is not None and (
            type(last_tick) is not int
            or not 0 <= last_tick < len(self.dataset.timestamps_utc) - self.start_index
        ):
            raise ValueError("ERA5 forcing checkpoint tick is outside the dataset")
        self.environmental_state = self._initial_environmental_state
        self.last_tick = None
        self.current_frame = None
        if last_tick is not None:
            for tick in range(last_tick + 1):
                self.step(
                    SchedulerNeutralProcessContext(tick=tick, step_index=tick)
                )


def run_era5_multihour_experiment(
    dataset: ERA5Dataset,
    grid: GridSpec,
    *,
    model_crs: str,
    plan: ERA5MultiHourPlan,
) -> ERA5MultiHourResult:
    """Replay a contiguous hourly ERA5 window through the V3 fixed-step runtime.

    Each completed hour publishes temperature as the canonical environmental
    state and retains wind, pressure, dewpoint and SST as typed observation
    layers. Dataset 1 has no precipitation, so soil moisture and surface water
    are deliberately carried forward unchanged.
    """
    if not isinstance(plan, ERA5MultiHourPlan):
        raise TypeError("plan must be an ERA5MultiHourPlan")
    if plan.start_index + plan.duration_hours > len(dataset.timestamps_utc):
        raise ValueError("plan extends beyond the available ERA5 observations")
    process = ERA5MultiHourForcingProcess(
        dataset, grid, model_crs=model_crs, start_index=plan.start_index
    )
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(build_fixed_step_registration(lambda _context: [process]))
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=plan.rng_seed),
        initial_state={"scenario": "era5-haiyan-multihour"},
    )
    runtime.start_run(created.run_id)

    frames = []
    for target_tick in range(1, plan.duration_hours + 1):
        runtime.advance_run(created.run_id, target_tick)
        if process.current_frame is None:
            raise RuntimeError("ERA5 process did not publish an hourly frame")
        frames.append(process.current_frame)
    return ERA5MultiHourResult(created.run_id, plan, tuple(frames))
