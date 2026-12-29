"""Compatibility facade for canonical UI observation contracts."""

# ruff: noqa: I001

from social_dynamics_simulation.ui.ui_observation_contracts import (
    CellLayerReading,
    EnvironmentSnapshot,
    EventObservation,
    FeatureDescriptor,
    LayerDescriptor,
    ProcessObservation,
    RasterObservation,
    SelectedCellInspection,
    WorldDescriptor,
    build_environment_snapshot,
    build_selected_cell_inspection,
    environment_snapshot_payload,
    event_observation_payload,
    process_observation_payload,
    selected_cell_inspection_payload,
)

__all__ = [
    "CellLayerReading",
    "EnvironmentSnapshot",
    "EventObservation",
    "FeatureDescriptor",
    "LayerDescriptor",
    "ProcessObservation",
    "RasterObservation",
    "SelectedCellInspection",
    "WorldDescriptor",
    "build_environment_snapshot",
    "build_selected_cell_inspection",
    "environment_snapshot_payload",
    "event_observation_payload",
    "process_observation_payload",
    "selected_cell_inspection_payload",
]
