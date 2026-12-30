"""Canonical UI module owners and compatibility facade identity tests."""

# ruff: noqa: I001

import ui_live_scenario as legacy_live
import ui_observation_contracts as legacy_observations
import ui_runtime_control as legacy_runtime
import ui_scenario_timeline as legacy_timeline
import ui_static_explorer as legacy_static
import social_dynamics_simulation.ui.ui_live_scenario as canonical_live
import social_dynamics_simulation.ui.ui_observation_contracts as canonical_observations
import social_dynamics_simulation.ui.ui_runtime_control as canonical_runtime
import social_dynamics_simulation.ui.ui_scenario_timeline as canonical_timeline
import social_dynamics_simulation.ui.ui_static_explorer as canonical_static


def test_legacy_ui_facades_reexport_canonical_objects():
    for name in ("render_live_scenario_app",):
        assert getattr(legacy_live, name) is getattr(canonical_live, name)

    for name in (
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
    ):
        assert getattr(legacy_observations, name) is getattr(
            canonical_observations, name
        )

    for name in ("RuntimeControlService", "create_local_server", "serve_local_ui"):
        assert getattr(legacy_runtime, name) is getattr(canonical_runtime, name)

    assert (
        legacy_timeline.render_scenario_timeline
        is canonical_timeline.render_scenario_timeline
    )
    assert (
        legacy_static.render_static_terrain_explorer
        is canonical_static.render_static_terrain_explorer
    )
