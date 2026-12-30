"""Controlled real-terrain hydrology orchestration tests on synthetic surfaces."""

# ruff: noqa: I001

import pytest

from social_dynamics_simulation.geography.world import GridSpec, RasterLayer
from social_dynamics_simulation.experiments.validation.real_terrain_hydrology import (
    run_real_terrain_hydrology_validation,
)


def _bowl_world():
    values = tuple(
        tuple(float(abs(row - 4) + abs(column - 4)) for column in range(9))
        for row in range(9)
    )
    return RasterLayer("elevation", "elevation", "m", values), GridSpec(9, 9, 30.0)


def test_controlled_storm_routes_synthetic_basin_runoff_into_floodplain():
    elevation, grid = _bowl_world()

    result = run_real_terrain_hydrology_validation(
        elevation,
        grid,
        ticks=3,
        rainfall_peak_mm_per_tick=50.0,
    )

    assert result.selected_channel_cell != (4, 4)
    assert result.channel_downstream_cell == (4, 4)
    assert result.reference_contributing_cells >= 1
    assert len(result.candidate_storage_cells) == 24
    assert result.total_runoff_volume_m3 > 0.0
    assert result.assigned_to_river_m3 > 0.0
    assert result.assigned_to_river_m3 + result.unassigned_runoff_m3 == pytest.approx(
        result.total_runoff_volume_m3
    )
    assert result.overbank_to_floodplain_m3 > 0.0
    assert result.final_floodplain_storage_m3 > 0.0
    assert result.final_inundated_cells
    assert result.maximum_floodplain_depth_m > 0.0
    assert result.environmental_balance_error_mm == pytest.approx(0.0)
    assert result.routing_balance_error_m3 == pytest.approx(0.0, abs=1e-9)
    assert result.river_balance_error_m3 == pytest.approx(0.0, abs=1e-9)
    assert result.floodplain_balance_error_m3 == pytest.approx(0.0, abs=1e-9)
    assert result.whole_experiment_balance_error_m3 == pytest.approx(0.0, abs=1e-9)


def test_real_terrain_hydrology_rejects_mismatched_grid_shape():
    elevation, _ = _bowl_world()

    with pytest.raises(ValueError, match="shape"):
        run_real_terrain_hydrology_validation(elevation, GridSpec(8, 9, 30.0))


def test_real_terrain_hydrology_rejects_invalid_rainfall():
    elevation, grid = _bowl_world()

    with pytest.raises(ValueError, match="rainfall_peak_mm_per_tick"):
        run_real_terrain_hydrology_validation(
            elevation, grid, rainfall_peak_mm_per_tick=0.0
        )


def test_real_terrain_hydrology_rejects_insufficient_valid_cells():
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        ((None, None, None), (None, 10.0, None), (None, None, None)),
    )

    with pytest.raises(ValueError, match="nine valid"):
        run_real_terrain_hydrology_validation(elevation, GridSpec(3, 3, 30.0))
