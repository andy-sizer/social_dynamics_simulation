"""Versioned, immutable observation DTOs for the early V3 simulator UI.

These records are presentation-boundary data, not mutable model state. They
carry explicit units, authoritative ticks and null no-data values.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass

from environment_state import EnvironmentalState
from geography_world import GeographicFeature, RasterLayer, World


def _require_identifier(value: object, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")


def _require_tick(value: object) -> None:
    if type(value) is not int or value < 0:
        raise ValueError("tick must be a non-negative integer")


@dataclass(frozen=True, slots=True)
class LayerDescriptor:
    """Stable metadata needed to label and render one raster layer."""

    layer_id: str
    semantic: str
    unit: str
    rows: int
    columns: int
    no_data_representation: str = "null"

    def __post_init__(self) -> None:
        _require_identifier(self.layer_id, "layer_id")
        _require_identifier(self.semantic, "semantic")
        _require_identifier(self.unit, "unit")
        if type(self.rows) is not int or self.rows < 1:
            raise ValueError("rows must be a positive integer")
        if type(self.columns) is not int or self.columns < 1:
            raise ValueError("columns must be a positive integer")
        if self.no_data_representation != "null":
            raise ValueError("no-data must be represented as null")


@dataclass(frozen=True, slots=True)
class FeatureDescriptor:
    """Stable, display-safe geographic feature metadata."""

    feature_id: str
    feature_type: str
    cells: tuple[tuple[int, int], ...]

    def __post_init__(self) -> None:
        _require_identifier(self.feature_id, "feature_id")
        _require_identifier(self.feature_type, "feature_type")
        if not self.cells:
            raise ValueError("feature cells must not be empty")
        if any(
            type(row) is not int or type(column) is not int or row < 0 or column < 0
            for row, column in self.cells
        ):
            raise ValueError("feature cells must contain non-negative integer indices")


@dataclass(frozen=True, slots=True)
class WorldDescriptor:
    """Versioned, serialisable description of the canonical model grid."""

    schema_version: str
    world_id: str
    rows: int
    columns: int
    cell_size_m: float
    origin_x_m: float
    origin_y_m: float
    coordinate_units: str
    layers: tuple[LayerDescriptor, ...]
    features: tuple[FeatureDescriptor, ...]

    def __post_init__(self) -> None:
        if self.schema_version != "sds-world-descriptor-v1":
            raise ValueError("unsupported world descriptor schema")
        _require_identifier(self.world_id, "world_id")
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
            raise ValueError("cell_size_m must be finite and positive")
        for name, value in (
            ("origin_x_m", self.origin_x_m),
            ("origin_y_m", self.origin_y_m),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{name} must be finite")
        if self.coordinate_units != "m":
            raise ValueError("initial world descriptor coordinates must use metres")
        if any(
            layer.rows != self.rows or layer.columns != self.columns
            for layer in self.layers
        ):
            raise ValueError("world descriptor layer dimensions must match grid")
        layer_ids = [layer.layer_id for layer in self.layers]
        if len(layer_ids) != len(set(layer_ids)):
            raise ValueError("world descriptor layer IDs must be unique")
        feature_ids = [feature.feature_id for feature in self.features]
        if len(feature_ids) != len(set(feature_ids)):
            raise ValueError("world descriptor feature IDs must be unique")
        for feature in self.features:
            if any(
                row >= self.rows or column >= self.columns
                for row, column in feature.cells
            ):
                raise ValueError("feature cell lies outside world descriptor bounds")


@dataclass(frozen=True, slots=True)
class RasterObservation:
    """One typed raster layer observed at one authoritative run tick."""

    schema_version: str
    run_id: str
    world_id: str
    layer_id: str
    semantic: str
    unit: str
    tick: int
    rows: int
    columns: int
    values: tuple[tuple[float | None, ...], ...]

    def __post_init__(self) -> None:
        if self.schema_version != "sds-raster-observation-v1":
            raise ValueError("unsupported raster observation schema")
        for label, value in (
            ("run_id", self.run_id),
            ("world_id", self.world_id),
            ("layer_id", self.layer_id),
            ("semantic", self.semantic),
            ("unit", self.unit),
        ):
            _require_identifier(value, label)
        _require_tick(self.tick)
        if type(self.rows) is not int or self.rows < 1:
            raise ValueError("rows must be a positive integer")
        if type(self.columns) is not int or self.columns < 1:
            raise ValueError("columns must be a positive integer")
        if not isinstance(self.values, tuple) or len(self.values) != self.rows:
            raise ValueError("raster observation row count is invalid")
        for row in self.values:
            if not isinstance(row, tuple) or len(row) != self.columns:
                raise ValueError("raster observation column count is invalid")
            for value in row:
                if value is not None and (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                ):
                    raise ValueError("raster values must be finite numbers or null")


@dataclass(frozen=True, slots=True)
class EnvironmentSnapshot:
    """Consistent world descriptor and raster observations for one run tick."""

    schema_version: str
    run_id: str
    tick: int
    world: WorldDescriptor
    rasters: tuple[RasterObservation, ...]

    def __post_init__(self) -> None:
        if self.schema_version != "sds-environment-snapshot-v1":
            raise ValueError("unsupported environment snapshot schema")
        _require_identifier(self.run_id, "run_id")
        _require_tick(self.tick)
        if not self.rasters:
            raise ValueError("environment snapshot must contain raster observations")
        descriptors = {layer.layer_id: layer for layer in self.world.layers}
        layer_ids = set()
        for raster in self.rasters:
            if (
                raster.run_id != self.run_id
                or raster.world_id != self.world.world_id
                or raster.tick != self.tick
                or raster.rows != self.world.rows
                or raster.columns != self.world.columns
            ):
                raise ValueError(
                    "snapshot raster identity, dimensions or tick mismatch"
                )
            if raster.layer_id in layer_ids:
                raise ValueError("snapshot raster layer IDs must be unique")
            descriptor = descriptors.get(raster.layer_id)
            if descriptor is None or (
                descriptor.semantic != raster.semantic or descriptor.unit != raster.unit
            ):
                raise ValueError("snapshot raster metadata does not match world layer")
            layer_ids.add(raster.layer_id)


def _feature_descriptor(feature: GeographicFeature) -> FeatureDescriptor:
    return FeatureDescriptor(
        feature_id=feature.feature_id,
        feature_type=feature.feature_type,
        cells=feature.cells,
    )


def _layer_descriptor(layer: RasterLayer) -> LayerDescriptor:
    rows, columns = layer.shape
    return LayerDescriptor(
        layer_id=layer.layer_id,
        semantic=layer.semantic,
        unit=layer.unit,
        rows=rows,
        columns=columns,
    )


def _raster_observation(
    run_id: str, world_id: str, tick: int, layer: RasterLayer
) -> RasterObservation:
    rows, columns = layer.shape
    return RasterObservation(
        schema_version="sds-raster-observation-v1",
        run_id=run_id,
        world_id=world_id,
        layer_id=layer.layer_id,
        semantic=layer.semantic,
        unit=layer.unit,
        tick=tick,
        rows=rows,
        columns=columns,
        values=layer.values,
    )


def build_environment_snapshot(
    run_id: str,
    tick: int,
    world: World,
    environmental_state: EnvironmentalState,
    *,
    additional_layers: tuple[RasterLayer, ...] = (),
) -> EnvironmentSnapshot:
    """Build a consistent immutable snapshot from one completed model safe point."""
    _require_identifier(run_id, "run_id")
    _require_tick(tick)
    expected_shape = (world.grid.rows, world.grid.columns)
    if not isinstance(additional_layers, tuple) or any(
        not isinstance(layer, RasterLayer) for layer in additional_layers
    ):
        raise ValueError("additional_layers must be a tuple of RasterLayer values")
    layers = (
        world.elevation,
        environmental_state.temperature_c,
        environmental_state.soil_moisture_mm,
        environmental_state.surface_water_mm,
        *additional_layers,
    )
    if any(layer.shape != expected_shape for layer in layers):
        raise ValueError("snapshot layer shape must match world grid")
    layer_descriptors = tuple(_layer_descriptor(layer) for layer in layers)
    world_descriptor = WorldDescriptor(
        schema_version="sds-world-descriptor-v1",
        world_id=world.world_id,
        rows=world.grid.rows,
        columns=world.grid.columns,
        cell_size_m=world.grid.cell_size_m,
        origin_x_m=world.grid.origin_x_m,
        origin_y_m=world.grid.origin_y_m,
        coordinate_units="m",
        layers=layer_descriptors,
        features=tuple(_feature_descriptor(feature) for feature in world.features),
    )
    rasters = tuple(
        _raster_observation(run_id, world.world_id, tick, layer) for layer in layers
    )
    return EnvironmentSnapshot(
        schema_version="sds-environment-snapshot-v1",
        run_id=run_id,
        tick=tick,
        world=world_descriptor,
        rasters=rasters,
    )


@dataclass(frozen=True, slots=True)
class CellLayerReading:
    """One selected-cell value with the layer's semantic and unit."""

    layer_id: str
    semantic: str
    unit: str
    value: float | None

    def __post_init__(self) -> None:
        for label, value in (
            ("layer_id", self.layer_id),
            ("semantic", self.semantic),
            ("unit", self.unit),
        ):
            _require_identifier(value, label)
        if self.value is not None and (
            isinstance(self.value, bool)
            or not isinstance(self.value, (int, float))
            or not math.isfinite(self.value)
        ):
            raise ValueError("cell reading must be a finite number or null")


@dataclass(frozen=True, slots=True)
class SelectedCellInspection:
    """Immutable inspection of one cell from a single environment snapshot."""

    schema_version: str
    run_id: str
    world_id: str
    tick: int
    row: int
    column: int
    centre_x_m: float
    centre_y_m: float
    readings: tuple[CellLayerReading, ...]
    feature_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.schema_version != "sds-selected-cell-v1":
            raise ValueError("unsupported selected-cell schema")
        _require_identifier(self.run_id, "run_id")
        _require_identifier(self.world_id, "world_id")
        _require_tick(self.tick)
        if type(self.row) is not int or self.row < 0:
            raise ValueError("row must be a non-negative integer")
        if type(self.column) is not int or self.column < 0:
            raise ValueError("column must be a non-negative integer")
        for label, value in (
            ("centre_x_m", self.centre_x_m),
            ("centre_y_m", self.centre_y_m),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{label} must be finite")
        if not self.readings:
            raise ValueError("selected-cell inspection must contain readings")
        ids = [reading.layer_id for reading in self.readings]
        if len(ids) != len(set(ids)):
            raise ValueError("selected-cell reading layer IDs must be unique")
        if any(
            not isinstance(feature_id, str) or not feature_id.strip()
            for feature_id in self.feature_ids
        ):
            raise ValueError("feature IDs must be non-empty strings")


def build_selected_cell_inspection(
    snapshot: EnvironmentSnapshot, row: int, column: int
) -> SelectedCellInspection:
    """Inspect a cell using only one immutable, authoritative snapshot."""
    if type(row) is not int or type(column) is not int:
        raise ValueError("row and column must be integers")
    if not (0 <= row < snapshot.world.rows and 0 <= column < snapshot.world.columns):
        raise IndexError("selected cell lies outside the world grid")
    x_m = snapshot.world.origin_x_m + (column + 0.5) * snapshot.world.cell_size_m
    y_m = snapshot.world.origin_y_m + (row + 0.5) * snapshot.world.cell_size_m
    readings = tuple(
        CellLayerReading(
            layer_id=raster.layer_id,
            semantic=raster.semantic,
            unit=raster.unit,
            value=raster.values[row][column],
        )
        for raster in snapshot.rasters
    )
    feature_ids = tuple(
        feature.feature_id
        for feature in snapshot.world.features
        if (row, column) in feature.cells
    )
    return SelectedCellInspection(
        schema_version="sds-selected-cell-v1",
        run_id=snapshot.run_id,
        world_id=snapshot.world.world_id,
        tick=snapshot.tick,
        row=row,
        column=column,
        centre_x_m=x_m,
        centre_y_m=y_m,
        readings=readings,
        feature_ids=feature_ids,
    )


def environment_snapshot_payload(snapshot: EnvironmentSnapshot) -> dict[str, object]:
    """Return a JSON-compatible payload for one immutable environment snapshot."""
    if not isinstance(snapshot, EnvironmentSnapshot):
        raise TypeError("snapshot must be an EnvironmentSnapshot")
    return asdict(snapshot)


def selected_cell_inspection_payload(
    inspection: SelectedCellInspection,
) -> dict[str, object]:
    """Return a JSON-compatible payload for one immutable selected-cell inspection."""
    if not isinstance(inspection, SelectedCellInspection):
        raise TypeError("inspection must be a SelectedCellInspection")
    return asdict(inspection)


def _validate_json_object(value: str, label: str) -> None:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a JSON object string")
    try:
        decoded = json.loads(value)
        if not isinstance(decoded, dict):
            raise ValueError(f"{label} must encode a JSON object")
        json.dumps(decoded, allow_nan=False)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a finite JSON object") from exc


@dataclass(frozen=True, slots=True)
class EventObservation:
    """Immutable, versioned record of one discrete runtime event."""

    schema_version: str
    event_id: str
    run_id: str
    tick: int
    event_type: str
    label: str
    source_subsystem: str
    data_schema_version: str
    data_json: str
    related_feature_ids: tuple[str, ...] = ()
    related_layer_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.schema_version != "sds-event-observation-v1":
            raise ValueError("unsupported event observation schema")
        for label, value in (
            ("event_id", self.event_id),
            ("run_id", self.run_id),
            ("event_type", self.event_type),
            ("label", self.label),
            ("source_subsystem", self.source_subsystem),
            ("data_schema_version", self.data_schema_version),
        ):
            _require_identifier(value, label)
        _require_tick(self.tick)
        _validate_json_object(self.data_json, "event data")
        for label, identifiers in (
            ("related_feature_ids", self.related_feature_ids),
            ("related_layer_ids", self.related_layer_ids),
        ):
            if not isinstance(identifiers, tuple) or any(
                not isinstance(identifier, str) or not identifier.strip()
                for identifier in identifiers
            ):
                raise ValueError(f"{label} must contain non-empty string IDs")
            if len(identifiers) != len(set(identifiers)):
                raise ValueError(f"{label} must be unique")


@dataclass(frozen=True, slots=True)
class ProcessObservation:
    """Immutable, versioned display/audit record for one process activation."""

    schema_version: str
    run_id: str
    tick: int
    process_id: str
    process_name: str
    protocol_version: str
    label: str
    diagnostics_json: str | None = None

    def __post_init__(self) -> None:
        if self.schema_version != "sds-process-observation-v1":
            raise ValueError("unsupported process observation schema")
        for label, value in (
            ("run_id", self.run_id),
            ("process_id", self.process_id),
            ("process_name", self.process_name),
            ("protocol_version", self.protocol_version),
            ("label", self.label),
        ):
            _require_identifier(value, label)
        _require_tick(self.tick)
        if self.diagnostics_json is not None:
            _validate_json_object(self.diagnostics_json, "process diagnostics")


def event_observation_payload(
    observation: EventObservation,
) -> dict[str, object]:
    """Return a JSON-compatible payload for one event observation."""
    if not isinstance(observation, EventObservation):
        raise TypeError("observation must be an EventObservation")
    return asdict(observation)


def process_observation_payload(
    observation: ProcessObservation,
) -> dict[str, object]:
    """Return a JSON-compatible payload for one process observation."""
    if not isinstance(observation, ProcessObservation):
        raise TypeError("observation must be a ProcessObservation")
    return asdict(observation)
