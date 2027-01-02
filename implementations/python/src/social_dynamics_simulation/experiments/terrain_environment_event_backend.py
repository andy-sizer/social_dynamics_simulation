"""Concrete environmental event handlers over the terrain runtime facade.

Storm lifecycle, rainfall pulse and prescribed drought forcing events are
translated into existing storm and soil-water process inputs. The backend owns no simulation clock or
environmental process equations.
"""

# ruff: noqa: I001

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Iterable
from dataclasses import dataclass, replace
from typing import Protocol, runtime_checkable

from social_dynamics_simulation.application.terrain_environment_simulation import (
    TerrainEnvironmentObservation,
    TerrainEnvironmentSimulation,
)
from social_dynamics_simulation.environment.processes.step import (
    EnvironmentalProcessConfig,
)
from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.environment.water.river_floodplain_config import (
    RiverFloodplainConfiguration,
)
from social_dynamics_simulation.environment.storms.collection import (
    StormCollectionPlan,
    StormInstancePlan,
    StormLifecycleTransition,
    StormTrackFix,
    compose_storm_rainfall,
)
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.environment.storms.scheduler_events import (
    StormLifecycleEvent,
)
from social_dynamics_simulation.geography.world import (
    RasterLayer,
    World,
    build_demo_river_floodplain_world,
    build_demo_world,
)
from social_dynamics_simulation.ui.ui_observation_contracts import EventObservation

from .environment_event_runner import EnvironmentalEvent


@runtime_checkable
class EnvironmentalEventHandler(Protocol):
    """Translate a portable event into validated handler input."""

    event_type: str

    def translate(self, event: EnvironmentalEvent) -> object: ...


@dataclass(frozen=True, slots=True)
class StormTrackUpdate:
    """One storm position/motion fix in model-grid cell coordinates."""

    centre_row: float
    centre_column: float
    velocity_rows_per_tick: float
    velocity_columns_per_tick: float
    storm_id: str = "demo-storm"

    def __post_init__(self) -> None:
        if not isinstance(self.storm_id, str) or not self.storm_id.strip():
            raise ValueError("storm_id must be a non-empty string")
        for name, value in (
            ("centre_row", self.centre_row),
            ("centre_column", self.centre_column),
            ("velocity_rows_per_tick", self.velocity_rows_per_tick),
            ("velocity_columns_per_tick", self.velocity_columns_per_tick),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{name} must be a finite number")


class StormTrackUpdateEventHandler:
    """Validate a track fix already transformed into model-grid coordinates.

    Geographic longitude/latitude must not be passed directly. A future
    georeferenced-world adapter must perform and record that transformation.
    """

    event_type = "storm_track_update"
    handler_version = "2"

    def translate(self, event: EnvironmentalEvent) -> StormTrackUpdate:
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.event_type != self.event_type:
            raise ValueError("event type does not match the storm track handler")
        payload = dict(event.payload)
        required = {
            "centre_row",
            "centre_column",
            "velocity_rows_per_tick",
            "velocity_columns_per_tick",
        }
        if frozenset(payload) not in {
            frozenset(required),
            frozenset(required | {"storm_id"}),
        }:
            raise ValueError("storm_track_update payload fields are invalid")
        storm_id = payload.get("storm_id", "demo-storm")
        if not isinstance(storm_id, str) or not storm_id.strip():
            raise ValueError("storm_id must be a non-empty string")
        try:
            values = {
                key: float(payload[key])
                for key in required
                if not isinstance(payload[key], bool)
                and isinstance(payload[key], (int, float))
            }
            if set(values) != required:
                raise ValueError("track coordinates and velocities must be numeric")
            return StormTrackUpdate(**values, storm_id=storm_id)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"invalid storm track update: {exc}") from exc


class StormLifecycleEventHandler:
    """Validate and translate independently identified storm lifecycle events."""

    event_type = "storm_lifecycle"
    handler_version = "3"

    def translate(self, event: EnvironmentalEvent) -> StormLifecycleEvent:
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.event_type != self.event_type:
            raise ValueError("event type does not match the storm handler")
        payload = dict(event.payload)
        action = payload.get("action")
        if not isinstance(action, str) or action not in {
            "start",
            "intensity_change",
            "end",
        }:
            raise ValueError(
                "storm_lifecycle action must be start, intensity_change or end"
            )
        storm_id = payload.get("storm_id", "demo-storm")
        if not isinstance(storm_id, str) or not storm_id.strip():
            raise ValueError("storm_id must be a non-empty string")
        initial_fields = {
            "centre_row",
            "centre_column",
            "radius_cells",
            "peak_rainfall_mm_per_tick",
            "velocity_rows_per_tick",
            "velocity_columns_per_tick",
            "initial_intensity_multiplier",
        }
        initial_state = None
        if action == "start":
            allowed = {"action", "storm_id"} | initial_fields
            if not set(payload).issubset(allowed):
                raise ValueError("storm start payload fields are invalid")
            supplied = set(payload) & initial_fields
            if supplied:
                defaults = {
                    "centre_row": 4.0,
                    "centre_column": 5.0,
                    "radius_cells": 3.0,
                    "peak_rainfall_mm_per_tick": 8.0,
                    "velocity_rows_per_tick": 0.0,
                    "velocity_columns_per_tick": 0.5,
                    "initial_intensity_multiplier": 1.0,
                }
                values = {}
                for key, default in defaults.items():
                    value = payload.get(key, default)
                    if (
                        isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(value)
                    ):
                        raise ValueError(f"{key} must be a finite number")
                    values[key] = float(value)
                initial_state = StormState(
                    storm_id=storm_id,
                    centre_row=values["centre_row"],
                    centre_column=values["centre_column"],
                    radius_cells=values["radius_cells"],
                    peak_rainfall_mm_per_tick=values["peak_rainfall_mm_per_tick"],
                    velocity_rows_per_tick=values["velocity_rows_per_tick"],
                    velocity_columns_per_tick=values["velocity_columns_per_tick"],
                    intensity_multiplier=values["initial_intensity_multiplier"],
                )
            multiplier = None
        elif action == "intensity_change":
            if set(payload) != {"action", "intensity_multiplier"} | (
                {"storm_id"} if "storm_id" in payload else set()
            ):
                raise ValueError(
                    "storm intensity payload fields do not match its action"
                )
            multiplier = payload.get("intensity_multiplier")
            if (
                isinstance(multiplier, bool)
                or not isinstance(multiplier, (int, float))
                or not math.isfinite(multiplier)
                or multiplier < 0
            ):
                raise ValueError("intensity_multiplier must be finite and non-negative")
            multiplier = float(multiplier)
        else:
            if set(payload) not in ({"action"}, {"action", "storm_id"}):
                raise ValueError("storm end payload fields do not match its action")
            multiplier = None
        return StormLifecycleEvent(
            event.tick, action, multiplier, event.event_id, storm_id, initial_state
        )


class RainfallPulseEventHandler:
    """Validate a uniform, explicit rainfall pulse in millimetres per tick."""

    event_type = "rainfall_pulse"
    handler_version = "1"

    def translate(self, event: EnvironmentalEvent) -> float:
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.event_type != self.event_type:
            raise ValueError("event type does not match the rainfall handler")
        payload = dict(event.payload)
        if set(payload) != {"rainfall_mm"}:
            raise ValueError("rainfall_pulse payload requires exactly rainfall_mm")
        amount = payload["rainfall_mm"]
        try:
            numeric_amount = float(amount)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("rainfall_mm must be finite and non-negative") from exc
        if (
            isinstance(amount, bool)
            or not isinstance(amount, (int, float))
            or not math.isfinite(numeric_amount)
            or numeric_amount < 0
        ):
            raise ValueError("rainfall_mm must be finite and non-negative")
        return numeric_amount


@dataclass(frozen=True, slots=True)
class DroughtForcingChange:
    """Prescribed precipitation reduction and ET demand for a drought phase."""

    action: str
    precipitation_multiplier: float | None = None
    evapotranspiration_mm_per_tick: float | None = None


class DroughtLifecycleEventHandler:
    """Translate a prescribed meteorological drought-forcing lifecycle.

    This is an explicit forcing scenario, not a drought-index calculation or
    a claim of observed hydrological drought. The precipitation multiplier
    scales the model's existing storm rainfall; ET demand is applied by the
    existing soil-water process.
    """

    event_type = "drought_lifecycle"
    handler_version = "1"

    def translate(self, event: EnvironmentalEvent) -> DroughtForcingChange:
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.event_type != self.event_type:
            raise ValueError("event type does not match the drought handler")
        payload = dict(event.payload)
        action = payload.get("action")
        if not isinstance(action, str) or action not in {
            "start",
            "intensity_change",
            "end",
        }:
            raise ValueError(
                "drought_lifecycle action must be start, intensity_change or end"
            )
        if action == "end":
            if set(payload) != {"action"}:
                raise ValueError("drought end payload requires exactly action")
            return DroughtForcingChange("end")
        if set(payload) != {
            "action",
            "precipitation_multiplier",
            "evapotranspiration_mm_per_tick",
        }:
            raise ValueError("drought start/intensity payload fields are invalid")
        multiplier = payload["precipitation_multiplier"]
        evapotranspiration = payload["evapotranspiration_mm_per_tick"]
        for name, value in (
            ("precipitation_multiplier", multiplier),
            ("evapotranspiration_mm_per_tick", evapotranspiration),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{name} must be a finite number")
        if not 0.0 <= multiplier <= 1.0:
            raise ValueError(
                "drought precipitation_multiplier must be between zero and one"
            )
        if evapotranspiration < 0:
            raise ValueError("drought evapotranspiration demand must be non-negative")
        return DroughtForcingChange(
            action, float(multiplier), float(evapotranspiration)
        )


class SpatialRainfallPulseEventHandler:
    """Validate a per-cell rainfall pulse grid in millimetres per model tick."""

    event_type = "spatial_rainfall_pulse"
    handler_version = "1"

    def translate(
        self, event: EnvironmentalEvent
    ) -> tuple[tuple[float | None, ...], ...]:
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.event_type != self.event_type:
            raise ValueError("event type does not match the spatial rainfall handler")
        payload = dict(event.payload)
        if set(payload) != {"rainfall_mm_grid"}:
            raise ValueError(
                "spatial_rainfall_pulse payload requires exactly rainfall_mm_grid"
            )
        raw_grid = payload["rainfall_mm_grid"]
        if not isinstance(raw_grid, list) or not raw_grid:
            raise ValueError("rainfall_mm_grid must be a non-empty rectangular array")
        columns = None
        rows: list[tuple[float | None, ...]] = []
        for row in raw_grid:
            if not isinstance(row, list) or not row:
                raise ValueError(
                    "rainfall_mm_grid must be a non-empty rectangular array"
                )
            if columns is None:
                columns = len(row)
            elif len(row) != columns:
                raise ValueError("rainfall_mm_grid must be rectangular")
            values: list[float | None] = []
            for amount in row:
                if amount is None:
                    values.append(None)
                    continue
                try:
                    numeric_amount = float(amount)
                except (TypeError, ValueError, OverflowError) as exc:
                    raise ValueError(
                        "spatial rainfall values must be finite and non-negative"
                    ) from exc
                if (
                    isinstance(amount, bool)
                    or not isinstance(amount, (int, float))
                    or not math.isfinite(numeric_amount)
                    or numeric_amount < 0
                ):
                    raise ValueError(
                        "spatial rainfall values must be finite and non-negative"
                    )
                values.append(numeric_amount)
            rows.append(tuple(values))
        return tuple(rows)


@dataclass(frozen=True, slots=True)
class EnvironmentalHazardEvent:
    """Validated, portable event-level representation for a hazard family."""

    event_type: str
    action: str
    affected_cells: tuple[tuple[int, int], ...]
    attributes: tuple[tuple[str, object], ...]


class EnvironmentalHazardEventHandler:
    """Validate prescribed/observed hazard occurrences without claiming physics.

    These first breadth handlers create typed, spatially explicit event records.
    They do not silently substitute for hydrodynamic, seismic, volcanic-plume
    or combustion process models. Their declared fields preserve the supplied
    observations/forcing so later process models can consume them explicitly.
    """

    handler_version = "1"

    _SPECS = {
        "river_flood_event": {
            "actions": {"onset", "update", "peak", "recession", "end"},
            "required": {"action", "affected_cells", "water_level_m"},
            "optional": {"discharge_m3_s", "reach_id", "source_id"},
            "numeric": {"water_level_m", "discharge_m3_s"},
        },
        "tsunami_event": {
            "actions": {"arrival", "wave_update", "recession", "end"},
            "required": {"action", "affected_cells", "wave_height_m"},
            "optional": {"source_id", "source_latitude", "source_longitude"},
            "numeric": {"wave_height_m", "source_latitude", "source_longitude"},
        },
        "storm_surge_event": {
            "actions": {"onset", "update", "peak", "recession", "end"},
            "required": {"action", "affected_cells", "surge_height_m"},
            "optional": {"source_id", "tide_level_m", "wave_height_m"},
            "numeric": {"surge_height_m", "tide_level_m", "wave_height_m"},
        },
        "volcanic_eruption": {
            "actions": {"eruption_start", "product_update", "eruption_end"},
            "required": {
                "action",
                "product",
                "affected_cells",
                "intensity",
                "intensity_unit",
            },
            "optional": {"volcano_id", "source_id"},
            "numeric": {"intensity"},
        },
        "earthquake_event": {
            "actions": {"occur"},
            "required": {
                "action",
                "affected_cells",
                "epicentre_row",
                "epicentre_column",
                "magnitude",
                "depth_km",
                "shaking_intensity",
                "intensity_scale",
            },
            "optional": {"source_id"},
            "numeric": {
                "epicentre_row",
                "epicentre_column",
                "magnitude",
                "depth_km",
                "shaking_intensity",
            },
        },
        "wildfire_event": {
            "actions": {
                "ignition",
                "spread",
                "intensity_change",
                "containment",
                "extinction",
            },
            "required": {"action", "affected_cells", "intensity", "intensity_unit"},
            "optional": {"fire_id", "source_id"},
            "numeric": {"intensity"},
        },
    }

    def __init__(self, event_type: str) -> None:
        if event_type not in self._SPECS:
            raise ValueError(
                f"unsupported environmental hazard event type: {event_type}"
            )
        self.event_type = event_type

    def translate(self, event: EnvironmentalEvent) -> EnvironmentalHazardEvent:
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.event_type != self.event_type:
            raise ValueError(
                "event type does not match the environmental hazard handler"
            )
        spec = self._SPECS[self.event_type]
        payload = dict(event.payload)
        keys = set(payload)
        if not spec["required"].issubset(keys) or not keys.issubset(
            spec["required"] | spec["optional"]
        ):
            raise ValueError(f"{self.event_type} payload fields are invalid")
        action = payload["action"]
        if not isinstance(action, str) or action not in spec["actions"]:
            raise ValueError(f"{self.event_type} action is invalid")
        cells = payload["affected_cells"]
        if not isinstance(cells, list) or not cells:
            raise ValueError(
                "affected_cells must be a non-empty list of [row, column] pairs"
            )
        normalised_cells = []
        for cell in cells:
            if (
                not isinstance(cell, list)
                or len(cell) != 2
                or any(type(index) is not int or index < 0 for index in cell)
            ):
                raise ValueError(
                    "affected_cells must contain non-negative integer [row, column] pairs"
                )
            normalised_cells.append((cell[0], cell[1]))
        if len(set(normalised_cells)) != len(normalised_cells):
            raise ValueError("affected_cells must not contain duplicates")
        attributes: dict[str, object] = {}
        for key in spec["numeric"]:
            if key not in payload:
                continue
            value = payload[key]
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{key} must be a finite number")
            if key not in {"source_latitude", "source_longitude"} and value < 0:
                raise ValueError(f"{key} must be non-negative")
            if key == "source_latitude" and not -90 <= value <= 90:
                raise ValueError("source_latitude must be between -90 and 90 degrees")
            if key == "source_longitude" and not -180 <= value <= 180:
                raise ValueError(
                    "source_longitude must be between -180 and 180 degrees"
                )
            attributes[key] = float(value)
        for key in spec["required"] | spec["optional"]:
            if (
                key not in payload
                or key in {"action", "affected_cells"}
                or key in spec["numeric"]
            ):
                continue
            value = payload[key]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key} must be a non-empty string")
            attributes[key] = value
        if self.event_type == "volcanic_eruption" and attributes["product"] not in {
            "ashfall",
            "lava",
            "pyroclastic_flow",
            "gas",
        }:
            raise ValueError(
                "volcanic product must be ashfall, lava, pyroclastic_flow or gas"
            )
        if self.event_type == "earthquake_event":
            if attributes["intensity_scale"] not in {"MMI", "PGA", "PGV", "custom"}:
                raise ValueError("intensity_scale must be MMI, PGA, PGV or custom")
        if self.event_type in {
            "river_flood_event",
            "tsunami_event",
            "storm_surge_event",
        }:
            if "source_id" in payload:
                source_id = payload["source_id"]
                if not isinstance(source_id, str) or not source_id.strip():
                    raise ValueError("source_id must be a non-empty string")
                attributes["source_id"] = source_id
        return EnvironmentalHazardEvent(
            self.event_type,
            action,
            tuple(normalised_cells),
            tuple(sorted(attributes.items())),
        )


class EnvironmentalEventHandlerRegistry:
    """Explicit event-type registry; unknown event types fail closed."""

    def __init__(self, handlers: Iterable[EnvironmentalEventHandler] = ()) -> None:
        self._handlers: dict[str, EnvironmentalEventHandler] = {}
        for handler in handlers:
            self.register(handler)

    def register(self, handler: EnvironmentalEventHandler) -> None:
        if not isinstance(handler, EnvironmentalEventHandler):
            raise TypeError("handler must implement event_type and translate()")
        if not isinstance(handler.event_type, str) or not handler.event_type.strip():
            raise ValueError("handler event_type must be a non-empty string")
        if handler.event_type in self._handlers:
            raise ValueError(f"handler already registered: {handler.event_type}")
        self._handlers[handler.event_type] = handler

    @property
    def versions(self) -> dict[str, str]:
        """Return stable handler-version declarations for run provenance."""
        return {
            event_type: str(getattr(handler, "handler_version", "unversioned"))
            for event_type, handler in sorted(self._handlers.items())
        }

    def resolve(self, event_type: str) -> EnvironmentalEventHandler:
        try:
            return self._handlers[event_type]
        except KeyError as exc:
            raise ValueError(
                f"no terrain/environment handler is registered for {event_type!r}"
            ) from exc


class TerrainEnvironmentEventBackend:
    """Execute environmental forcing and dispatch spatial hazard event records.

    A supplied World is used without implicit reprojection or resampling; the
    caller is responsible for constructing the intended target-grid geometry.
    Hazard event records preserve prescribed/observed footprints and metadata;
    they do not imply an unimplemented physical process model.
    """

    MAX_HORIZON = 10_000

    def __init__(
        self,
        *,
        horizon_exclusive: int | None = None,
        scenario_id: str = "valley_storm",
        storm_composition_policy: str = "additive",
        rng_seed: int = 42,
        route_runoff: bool = False,
        boundary_cells_are_outlets: bool = False,
        simulation: TerrainEnvironmentSimulation | None = None,
        handlers: EnvironmentalEventHandlerRegistry | None = None,
        world: World | None = None,
        environmental_state: EnvironmentalState | None = None,
        process_config: EnvironmentalProcessConfig | None = None,
        river_floodplain: RiverFloodplainConfiguration | None = None,
    ) -> None:
        if horizon_exclusive is not None and (
            type(horizon_exclusive) is not int
            or not 0 < horizon_exclusive <= self.MAX_HORIZON
        ):
            raise ValueError("horizon_exclusive must be an integer from 1 to 10000")
        if world is not None:
            if not isinstance(world, World):
                raise TypeError("world must be a World")
            scenario_id = "custom_world"
        elif scenario_id not in {
            "valley_storm",
            "river_floodplain",
            "spatial_soil",
        }:
            raise ValueError("unsupported terrain/environment scenario_id")
        if world is None and (
            environmental_state is not None
            or process_config is not None
            or river_floodplain is not None
        ):
            raise ValueError(
                "environmental_state, process_config and river_floodplain require an explicit world"
            )
        if environmental_state is not None and not isinstance(
            environmental_state, EnvironmentalState
        ):
            raise TypeError("environmental_state must be an EnvironmentalState")
        if process_config is not None and not isinstance(
            process_config, EnvironmentalProcessConfig
        ):
            raise TypeError("process_config must be an EnvironmentalProcessConfig")
        if river_floodplain is not None and not isinstance(
            river_floodplain, RiverFloodplainConfiguration
        ):
            raise TypeError("river_floodplain must be a RiverFloodplainConfiguration")
        if not isinstance(
            storm_composition_policy, str
        ) or storm_composition_policy not in {
            "additive",
            "maximum",
        }:
            raise ValueError("storm_composition_policy must be additive or maximum")
        if (
            scenario_id == "river_floodplain"
            and horizon_exclusive is not None
            and horizon_exclusive > 500
        ):
            raise ValueError(
                "river_floodplain demo forcing is configured for at most 500 ticks"
            )
        if type(rng_seed) is not int or not 0 <= rng_seed < (1 << 128):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")
        if (
            type(route_runoff) is not bool
            or type(boundary_cells_are_outlets) is not bool
        ):
            raise ValueError("runoff options must be booleans")
        if boundary_cells_are_outlets and not route_runoff:
            raise ValueError("boundary outlets require runoff routing")
        if (
            world is not None
            and river_floodplain is not None
            and (
                route_runoff
                or (process_config is not None and process_config.route_runoff)
            )
        ):
            raise ValueError(
                "imported river/floodplain coupling cannot also enable D8 runoff routing"
            )
        if simulation is not None and not isinstance(
            simulation, TerrainEnvironmentSimulation
        ):
            raise TypeError("simulation must be a TerrainEnvironmentSimulation")
        if handlers is not None and not isinstance(
            handlers, EnvironmentalEventHandlerRegistry
        ):
            raise TypeError("handlers must be an EnvironmentalEventHandlerRegistry")
        self._horizon = horizon_exclusive or 500
        self._horizon_explicit = horizon_exclusive is not None
        self._scenario_id = scenario_id
        self._world = world
        self._environmental_state = environmental_state
        self._process_config = process_config
        self._river_floodplain = river_floodplain
        self._storm_composition_policy = storm_composition_policy
        self._rng_seed = rng_seed
        self._route_runoff = route_runoff
        self._boundary_cells_are_outlets = boundary_cells_are_outlets
        self._simulation = simulation or TerrainEnvironmentSimulation()
        self._handlers = handlers or EnvironmentalEventHandlerRegistry(
            (
                StormLifecycleEventHandler(),
                StormTrackUpdateEventHandler(),
                RainfallPulseEventHandler(),
                SpatialRainfallPulseEventHandler(),
                DroughtLifecycleEventHandler(),
                *(
                    EnvironmentalHazardEventHandler(event_type)
                    for event_type in (
                        "river_flood_event",
                        "tsunami_event",
                        "storm_surge_event",
                        "volcanic_eruption",
                        "earthquake_event",
                        "wildfire_event",
                    )
                ),
            )
        )
        self._events: list[tuple[EnvironmentalEvent, object]] = []
        self._handler_versions_used: dict[str, str] = {}
        self._run_id: str | None = None
        self._recorded_rainfall_event_ids: set[str] = set()
        self._recorded_track_event_ids: set[str] = set()
        self._recorded_storm_event_ids: set[str] = set()
        self._primary_storm_id: str | None = None
        self._recorded_drought_event_ids: set[str] = set()
        self._recorded_hazard_event_ids: set[str] = set()
        self._plan_fingerprint: str | None = None
        self._declared_plan_fingerprint: str | None = None
        self._execution_mode: str | None = None

    def configure_plan_fingerprint(
        self, plan_fingerprint: str, execution_mode: str
    ) -> None:
        """Bind generic plan identity/mode before any events are scheduled."""
        if self._run_id is not None or self._events:
            raise RuntimeError("the event plan cannot change after scheduling")
        if (
            not isinstance(plan_fingerprint, str)
            or len(plan_fingerprint) != 64
            or any(char not in "0123456789abcdef" for char in plan_fingerprint)
        ):
            raise ValueError("plan_fingerprint must be a lowercase SHA-256 digest")
        if not isinstance(execution_mode, str) or execution_mode not in {
            "single",
            "concurrent",
            "sequential",
        }:
            raise ValueError("unsupported event execution mode")
        self._declared_plan_fingerprint = plan_fingerprint
        self._execution_mode = execution_mode
        self._plan_fingerprint = None

    def _world_fingerprint(self) -> str | None:
        """Fingerprint imported world geometry and elevation values."""
        if self._world is None:
            return None
        world = self._world
        payload = {
            "world_id": world.world_id,
            "grid": {
                "rows": world.grid.rows,
                "columns": world.grid.columns,
                "cell_size_m": world.grid.cell_size_m,
                "origin_x_m": world.grid.origin_x_m,
                "origin_y_m": world.grid.origin_y_m,
                "crs": world.grid.crs,
            },
            "elevation": world.elevation.values,
            "features": [
                {
                    "feature_id": feature.feature_id,
                    "feature_type": feature.feature_type,
                    "cells": feature.cells,
                }
                for feature in sorted(world.features, key=lambda item: item.feature_id)
            ],
        }
        encoded = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    @staticmethod
    def _raster_fingerprint_payload(layer: RasterLayer) -> dict[str, object]:
        return {
            "layer_id": layer.layer_id,
            "semantic": layer.semantic,
            "unit": layer.unit,
            "values": layer.values,
        }

    def _imported_forcing_payload(self) -> dict[str, object] | None:
        if self._world is None:
            return None
        environmental = self._environmental_state
        process = self._process_config or EnvironmentalProcessConfig(
            infiltration_capacity_mm=2.0,
            soil_capacity_mm=5.0,
            surface_water_capacity_mm=3.0,
            route_runoff=self._route_runoff,
            boundary_cells_are_outlets=self._boundary_cells_are_outlets,
        )
        river = self._river_floodplain
        return {
            "environmental_state": (
                None
                if environmental is None
                else {
                    "temperature": self._raster_fingerprint_payload(
                        environmental.temperature_c
                    ),
                    "soil_moisture": self._raster_fingerprint_payload(
                        environmental.soil_moisture_mm
                    ),
                    "surface_water": self._raster_fingerprint_payload(
                        environmental.surface_water_mm
                    ),
                }
            ),
            "process_config": {
                "infiltration_capacity_mm": process.infiltration_capacity_mm,
                "soil_capacity_mm": process.soil_capacity_mm,
                "surface_water_capacity_mm": process.surface_water_capacity_mm,
                "route_runoff": process.route_runoff,
                "boundary_cells_are_outlets": process.boundary_cells_are_outlets,
                "infiltration_capacity_by_cell_mm": (
                    None
                    if process.infiltration_capacity_by_cell_mm is None
                    else self._raster_fingerprint_payload(
                        process.infiltration_capacity_by_cell_mm
                    )
                ),
                "soil_capacity_by_cell_mm": (
                    None
                    if process.soil_capacity_by_cell_mm is None
                    else self._raster_fingerprint_payload(
                        process.soil_capacity_by_cell_mm
                    )
                ),
            },
            "river_floodplain": (
                None
                if river is None
                else {
                    "reach_cells": river.reach_cells,
                    "reaches": [
                        [item.reach_id, item.downstream_reach_id]
                        for item in river.reaches
                    ],
                    "geometries": [
                        [
                            item.reach_id,
                            item.length_m,
                            item.bottom_width_m,
                            item.side_slope_hv,
                            item.bankfull_depth_m,
                        ]
                        for item in river.geometries
                    ],
                    "initial_reach_states": [
                        [item.reach_id, item.stored_volume_m3]
                        for item in river.initial_reach_states
                    ],
                    "floodplain_state": self._raster_fingerprint_payload(
                        river.floodplain_state
                    ),
                    "floodplain_cells": river.floodplain_cells,
                    "reach_outflow_schedule_m3": river.reach_outflow_schedule_m3,
                    "floodplain_drainage_schedule_m3": (
                        river.floodplain_drainage_schedule_m3
                    ),
                    "minimum_inundation_depth_m": river.minimum_inundation_depth_m,
                    "boundary_cells_are_outlets": river.boundary_cells_are_outlets,
                }
            ),
        }

    @property
    def plan_fingerprint(self) -> str:
        """Return the canonical event/configuration SHA-256 fingerprint."""
        if self._plan_fingerprint is None:
            canonical = {
                "schema_version": "sds-environmental-event-backend-config-v1",
                "event_plan_fingerprint": self._declared_plan_fingerprint,
                "execution_mode": self._execution_mode,
                "horizon_exclusive": self._horizon,
                "scenario_id": self._scenario_id,
                "world_fingerprint": self._world_fingerprint(),
                "imported_forcing": self._imported_forcing_payload(),
                "storm_composition_policy": self._storm_composition_policy,
                "process_composition_fingerprint": (
                    TerrainEnvironmentSimulation.process_composition_plan_for_scenario(
                        self._scenario_id,
                        has_river_floodplain=(
                            self._river_floodplain is not None
                            or self._scenario_id == "river_floodplain"
                        ),
                    ).fingerprint
                ),
                "rng_seed": self._rng_seed,
                "route_runoff": self._route_runoff,
                "boundary_cells_are_outlets": self._boundary_cells_are_outlets,
                "handlers": dict(sorted(self._handler_versions_used.items())),
                "events": [
                    {
                        "event_id": event.event_id,
                        "event_type": event.event_type,
                        "tick": event.tick,
                        "payload": dict(event.payload),
                    }
                    for event, _ in self._events
                ],
            }
            encoded = json.dumps(
                canonical, sort_keys=True, separators=(",", ":"), allow_nan=False
            ).encode("utf-8")
            self._plan_fingerprint = hashlib.sha256(encoded).hexdigest()
        return self._plan_fingerprint

    @property
    def handler_versions_used(self) -> dict[str, str]:
        """Return a detached, deterministically ordered snapshot of used handlers.

        Only handlers that have translated at least one scheduled event are
        included. The returned dictionary is detached from backend state.
        """
        return dict(sorted(self._handler_versions_used.items()))

    def configure_horizon(self, horizon_exclusive: int) -> None:
        """Adopt the plan horizon before any events are scheduled."""
        if self._run_id is not None or self._events:
            raise RuntimeError("the backend horizon cannot change after scheduling")
        if (
            type(horizon_exclusive) is not int
            or not 0 < horizon_exclusive <= self.MAX_HORIZON
        ):
            raise ValueError("plan horizon must be an integer from 1 to 10000")
        if self._horizon_explicit and horizon_exclusive > self._horizon:
            raise ValueError("plan horizon exceeds the backend's configured horizon")
        if self._scenario_id == "river_floodplain" and horizon_exclusive > 500:
            raise ValueError(
                "river_floodplain demo forcing is configured for at most 500 ticks"
            )
        if not self._horizon_explicit:
            self._horizon = horizon_exclusive
        self._plan_fingerprint = None

    @property
    def run_id(self) -> str:
        if self._run_id is None:
            raise RuntimeError("backend has not started")
        return self._run_id

    def schedule(self, event: EnvironmentalEvent) -> None:
        if self._run_id is not None:
            raise RuntimeError("events cannot be scheduled after the run starts")
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.tick >= self._horizon:
            raise ValueError("event tick must be before the configured horizon")
        if any(existing.event_id == event.event_id for existing, _ in self._events):
            raise ValueError("event IDs must be unique within a backend run")
        handler = self._handlers.resolve(event.event_type)
        translated = handler.translate(event)
        handler_version = getattr(handler, "handler_version", "unversioned")
        if not isinstance(handler_version, str) or not handler_version.strip():
            raise ValueError("handler_version must be a non-empty string")
        if self._events and event.tick < self._events[-1][0].tick:
            raise ValueError("events must be scheduled in non-decreasing tick order")
        self._events.append((event, translated))
        self._handler_versions_used[event.event_type] = handler_version
        self._plan_fingerprint = None

    @staticmethod
    def _default_environmental_state(world: World) -> EnvironmentalState:
        """Create no-data-aligned neutral initial layers for an imported world."""

        def layer(layer_id: str, semantic: str, unit: str, value: float) -> RasterLayer:
            return RasterLayer(
                layer_id,
                semantic,
                unit,
                tuple(
                    tuple(value if cell is not None else None for cell in row)
                    for row in world.elevation.values
                ),
            )

        return EnvironmentalState(
            temperature_c=layer("temperature", "temperature", "degC", 20.0),
            soil_moisture_mm=layer("soil_moisture", "soil_moisture", "mm", 0.0),
            surface_water_mm=layer("surface_water", "surface_water", "mm", 0.0),
        )

    def _rainfall_schedule(
        self,
        storm_events: tuple[StormLifecycleEvent, ...],
        pulses: dict[int, float],
        spatial_pulses: dict[int, tuple[tuple[float | None, ...], ...]] | None = None,
        track_updates: tuple[tuple[EnvironmentalEvent, StormTrackUpdate], ...] = (),
        precipitation_multipliers: dict[int, float] | None = None,
    ) -> tuple[RasterLayer, ...]:
        """Compose independent storm fields and other rainfall inputs per tick."""
        spatial_pulses = spatial_pulses or {}
        precipitation_multipliers = precipitation_multipliers or {}
        world = self._world or (
            build_demo_river_floodplain_world()
            if self._scenario_id == "river_floodplain"
            else build_demo_world()
        )
        track_by_storm: dict[str, list[tuple[int, StormTrackUpdate]]] = {}
        for event, update in track_updates:
            track_by_storm.setdefault(update.storm_id, []).append((event.tick, update))

        storm_layers: tuple[RasterLayer, ...]
        if storm_events:
            lifecycle_by_storm: dict[str, list[StormLifecycleEvent]] = {}
            for event in storm_events:
                lifecycle_by_storm.setdefault(event.storm_id, []).append(event)
            storm_plans: list[StormInstancePlan] = []
            for storm_id in sorted(lifecycle_by_storm):
                transitions = tuple(
                    StormLifecycleTransition(
                        event.tick, event.action, event.intensity_multiplier
                    )
                    for event in lifecycle_by_storm[storm_id]
                )
                fixes = tuple(
                    StormTrackFix(
                        tick,
                        update.centre_row,
                        update.centre_column,
                        update.velocity_rows_per_tick,
                        update.velocity_columns_per_tick,
                    )
                    for tick, update in sorted(
                        track_by_storm.get(storm_id, []), key=lambda item: item[0]
                    )
                )
                start_event = next(
                    event
                    for event in lifecycle_by_storm[storm_id]
                    if event.action == "start"
                )
                initial = start_event.initial_state or StormState(
                    storm_id=storm_id,
                    centre_row=4.0,
                    centre_column=5.0,
                    radius_cells=3.0,
                    peak_rainfall_mm_per_tick=8.0,
                    velocity_columns_per_tick=0.5,
                )
                storm_plans.append(
                    StormInstancePlan(storm_id, initial, transitions, fixes)
                )
            unknown_track_ids = set(track_by_storm) - set(lifecycle_by_storm)
            if unknown_track_ids:
                raise ValueError(
                    "storm track updates refer to unknown storm IDs: "
                    + ", ".join(sorted(unknown_track_ids))
                )
            collection = StormCollectionPlan(
                tuple(storm_plans),
                self._horizon,
                self._storm_composition_policy,
            )
            storm_layers = tuple(
                frame.rainfall for frame in compose_storm_rainfall(world, collection)
            )
        else:
            storm_layers = tuple(
                RasterLayer(
                    f"environmental-event-rainfall-{tick}",
                    "rainfall",
                    "mm",
                    tuple(
                        tuple(0.0 if value is not None else None for value in row)
                        for row in world.elevation.values
                    ),
                )
                for tick in range(self._horizon)
            )

        layers: list[RasterLayer] = []
        for tick, storm_layer in enumerate(storm_layers):
            pulse = pulses.get(tick, 0.0)
            spatial = spatial_pulses.get(tick)
            if spatial is not None and (
                len(spatial) != world.grid.rows
                or any(len(row) != world.grid.columns for row in spatial)
            ):
                raise ValueError("spatial rainfall grid must match the world grid")
            combined_rows: list[tuple[float | None, ...]] = []
            for row_index, row in enumerate(storm_layer.values):
                combined: list[float | None] = []
                for column_index, value in enumerate(row):
                    spatial_value = (
                        spatial[row_index][column_index]
                        if spatial is not None
                        else (None if value is None else 0.0)
                    )
                    if (value is None) != (spatial_value is None):
                        raise ValueError(
                            "spatial rainfall grid must preserve the world's no-data mask"
                        )
                    combined.append(
                        None
                        if value is None
                        else (value + pulse + float(spatial_value))
                        * precipitation_multipliers.get(tick, 1.0)
                    )
                combined_rows.append(tuple(combined))
            layers.append(
                RasterLayer(
                    f"environmental-event-rainfall-{tick}",
                    "rainfall",
                    "mm",
                    tuple(combined_rows),
                )
            )
        return tuple(layers)

    def attach_restored_run(
        self, run_id: str, events: tuple[EnvironmentalEvent, ...]
    ) -> None:
        """Attach the handler to a checkpoint-restored run.

        The caller must supply the exact original event plan. The runtime
        checkpoint already contains the translated process forcing and
        lifecycle continuation; this method restores only handler bookkeeping.
        """
        if self._run_id is not None or self._events:
            raise RuntimeError("a backend with scheduled events cannot attach a run")
        if not isinstance(run_id, str) or not run_id.strip():
            raise ValueError("run_id must be a non-empty string")
        if not isinstance(events, tuple) or not events:
            raise ValueError("events must be a non-empty tuple")
        for event in events:
            self.schedule(event)
        snapshot = self._simulation.observe(run_id, history_limit=1).run
        manifest = self._simulation.run_manifest(run_id)
        manifest_versions = dict(manifest.handler_versions_used)
        if (
            manifest.schema_version == "sds-run-manifest-v3"
            and manifest_versions != self.handler_versions_used
        ):
            raise ValueError(
                "restored environmental handler versions do not match the checkpoint manifest"
            )
        if snapshot.tick > self._horizon:
            raise ValueError("restored run is beyond the configured backend horizon")
        self._run_id = run_id
        restored_storm_ids = sorted(
            {
                translated.storm_id
                for event, translated in self._events
                if event.event_type == "storm_lifecycle"
            }
        )
        self._primary_storm_id = restored_storm_ids[0] if restored_storm_ids else None
        self._recorded_rainfall_event_ids = {
            event.event_id
            for event, _ in self._events
            if event.event_type in {"rainfall_pulse", "spatial_rainfall_pulse"}
            and event.tick < snapshot.tick
        }
        self._recorded_track_event_ids = {
            event.event_id
            for event, _ in self._events
            if event.event_type == "storm_track_update" and event.tick < snapshot.tick
        }
        self._recorded_storm_event_ids = {
            event.event_id
            for event, translated in self._events
            if event.event_type == "storm_lifecycle" and event.tick < snapshot.tick
        }
        self._recorded_drought_event_ids = {
            event.event_id
            for event, _ in self._events
            if event.event_type == "drought_lifecycle" and event.tick < snapshot.tick
        }

    def prepare(self):
        """Create the runtime run without starting it, for live-control clients."""
        if self._run_id is not None:
            return self._simulation.observe(self._run_id).run
        if not self._events:
            raise ValueError("at least one environmental event is required")

        storm_events = tuple(
            translated
            for event, translated in self._events
            if event.event_type == "storm_lifecycle"
        )
        rainfall_events = tuple(
            (event, float(translated))
            for event, translated in self._events
            if event.event_type == "rainfall_pulse"
        )
        spatial_rainfall_events = tuple(
            (event, translated)
            for event, translated in self._events
            if event.event_type == "spatial_rainfall_pulse"
        )
        track_update_events = tuple(
            (event, translated)
            for event, translated in self._events
            if event.event_type == "storm_track_update"
        )
        drought_events = tuple(
            (event, translated)
            for event, translated in self._events
            if event.event_type == "drought_lifecycle"
        )
        if track_update_events and not storm_events:
            raise ValueError("storm_track_update requires an explicit storm lifecycle")
        actual_storm_events = storm_events
        storm_ids = sorted({event.storm_id for event in actual_storm_events})
        self._primary_storm_id = storm_ids[0] if storm_ids else None
        runtime_storm_events = (
            tuple(
                event
                for event in actual_storm_events
                if event.storm_id == self._primary_storm_id
            )
            if self._primary_storm_id is not None
            else (
                StormLifecycleEvent(0, "start"),
                StormLifecycleEvent(0, "end"),
            )
        )

        rainfall_schedule: tuple[RasterLayer, ...] = ()
        evapotranspiration_schedule: tuple[RasterLayer, ...] = ()
        precipitation_multipliers: dict[int, float] = {}
        hazard_events = tuple(
            (event, translated)
            for event, translated in self._events
            if isinstance(translated, EnvironmentalHazardEvent)
        )
        validation_world = self._world or (
            build_demo_river_floodplain_world()
            if self._scenario_id == "river_floodplain"
            else build_demo_world()
        )
        for event, hazard in hazard_events:
            if any(
                not validation_world.grid.contains(cell)
                for cell in hazard.affected_cells
            ):
                raise ValueError(
                    f"{event.event_type} affected_cells contain a cell outside the world grid"
                )
            if any(
                validation_world.elevation.sample(cell) is None
                for cell in hazard.affected_cells
            ):
                raise ValueError(
                    f"{event.event_type} affected_cells cannot target no-data cells"
                )
            attributes = dict(hazard.attributes)
            if hazard.event_type == "earthquake_event" and not (
                0 <= attributes["epicentre_row"] < validation_world.grid.rows
                and 0 <= attributes["epicentre_column"] < validation_world.grid.columns
            ):
                raise ValueError("earthquake epicentre must lie inside the world grid")

        if drought_events:
            drought_start = [
                item for _, item in drought_events if item.action == "start"
            ]
            drought_end = [item for _, item in drought_events if item.action == "end"]
            if len(drought_start) != 1 or len(drought_end) != 1:
                raise ValueError(
                    "drought lifecycle requires exactly one start and one end event"
                )
            start_tick = next(
                event.tick for event, item in drought_events if item.action == "start"
            )
            end_tick = next(
                event.tick for event, item in drought_events if item.action == "end"
            )
            if end_tick <= start_tick:
                raise ValueError("drought end must occur after drought start")
            change_ticks = [
                event.tick
                for event, item in drought_events
                if item.action == "intensity_change"
            ]
            if any(not start_tick < tick < end_tick for tick in change_ticks) or len(
                set(change_ticks)
            ) != len(change_ticks):
                raise ValueError(
                    "drought intensity changes must occur at distinct ticks strictly between start and end"
                )
            drought_by_tick: dict[int, list[DroughtForcingChange]] = {}
            for event, change in drought_events:
                drought_by_tick.setdefault(event.tick, []).append(change)
            world = self._world or (
                build_demo_river_floodplain_world()
                if self._scenario_id == "river_floodplain"
                else build_demo_world()
            )
            drought_active = False
            precipitation_multiplier = 1.0
            evapotranspiration_mm = 0.0
            et_layers: list[RasterLayer] = []
            for tick in range(self._horizon):
                for change in drought_by_tick.get(tick, []):
                    if change.action == "start":
                        if drought_active:
                            raise ValueError(
                                "drought cannot start while already active"
                            )
                        drought_active = True
                        precipitation_multiplier = float(
                            change.precipitation_multiplier
                        )
                        evapotranspiration_mm = float(
                            change.evapotranspiration_mm_per_tick
                        )
                    elif change.action == "intensity_change":
                        if not drought_active:
                            raise ValueError(
                                "drought intensity cannot change while inactive"
                            )
                        precipitation_multiplier = float(
                            change.precipitation_multiplier
                        )
                        evapotranspiration_mm = float(
                            change.evapotranspiration_mm_per_tick
                        )
                    else:
                        if not drought_active:
                            raise ValueError("drought cannot end while inactive")
                        drought_active = False
                        precipitation_multiplier = 1.0
                        evapotranspiration_mm = 0.0
                precipitation_multipliers[tick] = (
                    precipitation_multiplier if drought_active else 1.0
                )
                et_layers.append(
                    RasterLayer(
                        f"drought-evapotranspiration-demand-{tick}",
                        "evapotranspiration_demand",
                        "mm",
                        tuple(
                            tuple(
                                evapotranspiration_mm if value is not None else None
                                for value in row
                            )
                            for row in world.elevation.values
                        ),
                    )
                )
            if drought_active:
                raise ValueError(
                    "drought lifecycle must end within the configured run horizon"
                )
            evapotranspiration_schedule = tuple(et_layers)
        if (
            actual_storm_events
            or rainfall_events
            or spatial_rainfall_events
            or track_update_events
            or drought_events
        ):
            pulses: dict[int, float] = {}
            for event, amount in rainfall_events:
                pulses[event.tick] = pulses.get(event.tick, 0.0) + amount
            spatial_pulses: dict[int, tuple[tuple[float | None, ...], ...]] = {}
            for event, grid in spatial_rainfall_events:
                previous = spatial_pulses.get(event.tick)
                if previous is None:
                    spatial_pulses[event.tick] = grid
                    continue
                if len(previous) != len(grid) or any(
                    len(left) != len(right) for left, right in zip(previous, grid)
                ):
                    raise ValueError(
                        "same-tick spatial rainfall pulses must have matching grids"
                    )
                combined: list[tuple[float | None, ...]] = []
                for left_row, right_row in zip(previous, grid):
                    row_values: list[float | None] = []
                    for left, right in zip(left_row, right_row):
                        if (left is None) != (right is None):
                            raise ValueError(
                                "same-tick spatial rainfall pulses must share no-data masks"
                            )
                        row_values.append(None if left is None else left + float(right))
                    combined.append(tuple(row_values))
                spatial_pulses[event.tick] = tuple(combined)
            rainfall_schedule = self._rainfall_schedule(
                actual_storm_events,
                pulses,
                spatial_pulses,
                track_update_events,
                precipitation_multipliers,
            )

        ordered_runtime_events = tuple(
            sorted(runtime_storm_events, key=lambda item: item.tick)
        )
        if self._world is not None:
            primary_start = next(
                event for event in ordered_runtime_events if event.action == "start"
            )
            primary_storm = primary_start.initial_state or StormState(
                storm_id=primary_start.storm_id,
                centre_row=4.0,
                centre_column=5.0,
                radius_cells=3.0,
                peak_rainfall_mm_per_tick=8.0,
                velocity_columns_per_tick=0.5,
            )
            environmental_state = (
                self._environmental_state
                or self._default_environmental_state(self._world)
            )
            process_config = self._process_config or EnvironmentalProcessConfig(
                infiltration_capacity_mm=2.0,
                soil_capacity_mm=5.0,
                surface_water_capacity_mm=3.0,
                route_runoff=self._route_runoff,
                boundary_cells_are_outlets=self._boundary_cells_are_outlets,
            )
            created = self._simulation.create_world_run(
                self._world,
                environmental_state,
                primary_storm,
                process_config,
                ordered_runtime_events,
                rng_seed=self._rng_seed,
                rainfall_schedule_mm=rainfall_schedule,
                evapotranspiration_schedule_mm=evapotranspiration_schedule,
                river_floodplain=self._river_floodplain,
                source_config_fingerprint=self.plan_fingerprint,
                handler_versions_used=self.handler_versions_used,
                record_storm_events=False,
            )
        else:
            created = self._simulation.create_event_run(
                ordered_runtime_events,
                rng_seed=self._rng_seed,
                scenario_id=self._scenario_id,
                route_runoff=self._route_runoff,
                boundary_cells_are_outlets=self._boundary_cells_are_outlets,
                rainfall_schedule_mm=rainfall_schedule,
                evapotranspiration_schedule_mm=evapotranspiration_schedule,
                source_config_fingerprint=self.plan_fingerprint,
                handler_versions_used=self.handler_versions_used,
                record_storm_events=False,
            )
        self._run_id = created.run_id
        return created

    def start(self) -> None:
        if self._run_id is None:
            self.prepare()
        self._simulation.start_run(self.run_id)

    def advance_to(self, exclusive_tick: int):
        if self._run_id is None:
            raise RuntimeError("backend has not been prepared")
        if type(exclusive_tick) is not int or not 0 <= exclusive_tick <= self._horizon:
            raise ValueError("exclusive_tick must be within the configured horizon")

        current_tick = self._simulation.observe(self._run_id, history_limit=1).run.tick
        if current_tick > exclusive_tick:
            raise ValueError("event backend cannot move the runtime backwards")
        if any(
            event.event_type in {"rainfall_pulse", "spatial_rainfall_pulse"}
            and event.tick < current_tick
            and event.event_id not in self._recorded_rainfall_event_ids
            for event, _ in self._events
        ):
            raise RuntimeError("a rainfall pulse event was missed by the runtime")
        if any(
            event.event_type == "storm_track_update"
            and event.tick < current_tick
            and event.event_id not in self._recorded_track_event_ids
            for event, _ in self._events
        ):
            raise RuntimeError("a storm track update event was missed by the runtime")
        if any(
            event.event_type == "storm_lifecycle"
            and event.tick < current_tick
            and event.event_id not in self._recorded_storm_event_ids
            for event, translated in self._events
        ):
            raise RuntimeError("a storm lifecycle event was missed by the runtime")
        if any(
            isinstance(translated, EnvironmentalHazardEvent)
            and event.tick < current_tick
            and event.event_id not in self._recorded_hazard_event_ids
            for event, translated in self._events
        ):
            raise RuntimeError(
                "an environmental hazard event was missed by the runtime"
            )

        result = None
        observation = self._simulation.observe(self._run_id, history_limit=1)
        pulse_events = [
            (event, translated)
            for event, translated in self._events
            if event.event_type in {"rainfall_pulse", "spatial_rainfall_pulse"}
            and current_tick <= event.tick < exclusive_tick
            and event.event_id not in self._recorded_rainfall_event_ids
        ]
        track_events = [
            (event, translated)
            for event, translated in self._events
            if event.event_type == "storm_track_update"
            and current_tick <= event.tick < exclusive_tick
            and event.event_id not in self._recorded_track_event_ids
        ]
        drought_runtime_events = [
            (event, translated)
            for event, translated in self._events
            if event.event_type == "drought_lifecycle"
            and current_tick <= event.tick < exclusive_tick
            and event.event_id not in self._recorded_drought_event_ids
        ]
        hazard_runtime_events = [
            (event, translated)
            for event, translated in self._events
            if isinstance(translated, EnvironmentalHazardEvent)
            and current_tick <= event.tick < exclusive_tick
            and event.event_id not in self._recorded_hazard_event_ids
        ]
        storm_runtime_events = [
            (event, translated)
            for event, translated in self._events
            if event.event_type == "storm_lifecycle"
            and current_tick <= event.tick < exclusive_tick
            and event.event_id not in self._recorded_storm_event_ids
        ]
        pulse_ticks = sorted(
            {event.tick for event, _ in pulse_events}
            | {event.tick for event, _ in track_events}
            | {event.tick for event, _ in drought_runtime_events}
            | {event.tick for event, _ in hazard_runtime_events}
            | {event.tick for event, _ in storm_runtime_events}
        )
        for pulse_tick in pulse_ticks:
            if current_tick < pulse_tick:
                result, observation = self._simulation.advance_run(
                    self._run_id, pulse_tick
                )
                current_tick = pulse_tick
            # Record all same-tick event types in the original plan order.
            pending_ids = {
                event.event_id
                for event, _ in (
                    pulse_events
                    + track_events
                    + storm_runtime_events
                    + drought_runtime_events
                    + hazard_runtime_events
                )
                if event.tick == pulse_tick
            }
            for event, translated in self._events:
                if event.tick != pulse_tick or event.event_id not in pending_ids:
                    continue
                if event.event_type == "rainfall_pulse":
                    recorded_type = "rainfall_pulse_applied"
                    schema_version = "rainfall-pulse-v1"
                    label = f"Rainfall pulse applied at model tick {pulse_tick}"
                    data = {"event_tick": pulse_tick, "rainfall_mm": float(translated)}
                    source = "environmental_event_handler"
                    recorded_ids = self._recorded_rainfall_event_ids
                elif event.event_type == "spatial_rainfall_pulse":
                    values = [
                        value
                        for row in translated
                        for value in row
                        if value is not None
                    ]
                    encoded_grid = json.dumps(
                        translated, separators=(",", ":"), allow_nan=False
                    ).encode("utf-8")
                    recorded_type = "spatial_rainfall_pulse_applied"
                    schema_version = "spatial-rainfall-pulse-v1"
                    label = f"Spatial rainfall pulse applied at model tick {pulse_tick}"
                    data = {
                        "event_tick": pulse_tick,
                        "grid_sha256": hashlib.sha256(encoded_grid).hexdigest(),
                        "valid_cell_count": len(values),
                        "mean_rainfall_mm": sum(values) / len(values)
                        if values
                        else 0.0,
                        "max_rainfall_mm": max(values, default=0.0),
                    }
                    source = "environmental_event_handler"
                    recorded_ids = self._recorded_rainfall_event_ids
                elif event.event_type == "storm_track_update":
                    recorded_type = "storm_track_updated"
                    schema_version = "storm-track-update-v1"
                    label = f"Storm track updated at model tick {pulse_tick}"
                    data = {
                        "event_tick": pulse_tick,
                        "storm_id": translated.storm_id,
                        "centre_row": translated.centre_row,
                        "centre_column": translated.centre_column,
                        "velocity_rows_per_tick": translated.velocity_rows_per_tick,
                        "velocity_columns_per_tick": translated.velocity_columns_per_tick,
                        "coordinate_space": "model_grid_cells",
                    }
                    source = "environmental_event_handler"
                    recorded_ids = self._recorded_track_event_ids
                elif event.event_type == "storm_lifecycle":
                    recorded_type, action_label = {
                        "start": ("storm_started", "Storm started"),
                        "intensity_change": (
                            "storm_intensity_changed",
                            "Storm intensity changed",
                        ),
                        "end": ("storm_ended", "Storm ended"),
                    }[translated.action]
                    schema_version = "storm-lifecycle-event-v1"
                    label = f"{action_label}: {translated.storm_id}"
                    data = {
                        "storm_id": translated.storm_id,
                        "action": translated.action,
                        "intensity_multiplier": translated.intensity_multiplier,
                        "initial_state": (
                            {
                                "centre_row": translated.initial_state.centre_row,
                                "centre_column": translated.initial_state.centre_column,
                                "radius_cells": translated.initial_state.radius_cells,
                                "peak_rainfall_mm_per_tick": (
                                    translated.initial_state.peak_rainfall_mm_per_tick
                                ),
                                "velocity_rows_per_tick": (
                                    translated.initial_state.velocity_rows_per_tick
                                ),
                                "velocity_columns_per_tick": (
                                    translated.initial_state.velocity_columns_per_tick
                                ),
                                "intensity_multiplier": (
                                    translated.initial_state.intensity_multiplier
                                ),
                            }
                            if translated.initial_state is not None
                            else None
                        ),
                    }
                    source = "storm_model"
                    recorded_ids = self._recorded_storm_event_ids
                elif event.event_type == "drought_lifecycle":
                    recorded_type, action_label = {
                        "start": ("drought_started", "Drought forcing started"),
                        "intensity_change": (
                            "drought_intensity_changed",
                            "Drought forcing intensity changed",
                        ),
                        "end": ("drought_ended", "Drought forcing ended"),
                    }[translated.action]
                    schema_version = "drought-forcing-lifecycle-v1"
                    label = f"{action_label} at model tick {pulse_tick}"
                    data = {
                        "event_tick": pulse_tick,
                        "action": translated.action,
                        "precipitation_multiplier": translated.precipitation_multiplier,
                        "evapotranspiration_mm_per_tick": (
                            translated.evapotranspiration_mm_per_tick
                        ),
                        "interpretation": ("prescribed_meteorological_drought_forcing"),
                    }
                    source = "environmental_event_handler"
                    recorded_ids = self._recorded_drought_event_ids
                elif isinstance(translated, EnvironmentalHazardEvent):
                    attributes = dict(translated.attributes)
                    recorded_type = f"{event.event_type}_recorded"
                    schema_version = f"{event.event_type}-v1"
                    label = f"{event.event_type.replace('_', ' ').title()}: {translated.action}"
                    data = {
                        "event_tick": pulse_tick,
                        "action": translated.action,
                        "affected_cells": translated.affected_cells,
                        "attributes": attributes,
                        "representation": "prescribed_or_observed_event_record",
                        "physical_model_status": "event_handler_only",
                    }
                    source = "environmental_hazard_handler"
                    recorded_ids = self._recorded_hazard_event_ids
                else:
                    continue
                self._simulation.record_event(
                    self._run_id,
                    EventObservation(
                        schema_version="sds-event-observation-v1",
                        event_id=event.event_id,
                        run_id=self._run_id,
                        tick=pulse_tick,
                        event_type=recorded_type,
                        label=label,
                        source_subsystem=source,
                        data_schema_version=schema_version,
                        data_json=json.dumps(
                            data,
                            sort_keys=True,
                            separators=(",", ":"),
                            allow_nan=False,
                        ),
                    ),
                )
                recorded_ids.add(event.event_id)

        if current_tick < exclusive_tick:
            result, observation = self._simulation.advance_run(
                self._run_id, exclusive_tick
            )
        if result is None:
            result, observation = self._simulation.advance_run(
                self._run_id, exclusive_tick
            )
        return result, observation

    def observe(self) -> TerrainEnvironmentObservation:
        if self._run_id is None:
            raise RuntimeError("backend has not started")
        observation = self._simulation.observe(self._run_id, history_limit=500)
        records = list(observation.history.records)
        cursor = observation.history.next_cursor
        snapshot_count = observation.history.snapshot_count
        while cursor is not None:
            page = self._simulation.observe(
                self._run_id, history_limit=500, cursor=cursor
            ).history
            if page.snapshot_count != snapshot_count:
                raise RuntimeError("history pagination snapshot changed during read")
            records.extend(page.records)
            cursor = page.next_cursor
        if len(records) != snapshot_count:
            raise RuntimeError("complete history pagination returned missing records")
        complete_history = replace(
            observation.history,
            records=tuple(records),
            next_cursor=None,
            has_more=False,
        )
        return replace(observation, history=complete_history)
