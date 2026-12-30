"""Reference-case and sensitivity tests for simplified river/floodplain accounting.

These tests establish monotonic and conservation properties of the current
explicit-input prototype. They do not validate a calibrated hydrological
forecast or infer a discharge law.
"""

import pytest

from social_dynamics_simulation.environment.water.floodplain_exchange import (
    advance_floodplain_storage,
    partition_channel_overbank,
)
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from social_dynamics_simulation.geography.rivers.network_integration import (
    integrate_river_accounting,
)
from social_dynamics_simulation.geography.rivers.reach_network import RiverReachLink
from social_dynamics_simulation.geography.world import RasterLayer


def _reach_geometry(reach_id: str, *, width_m: float = 4.0) -> RiverReachGeometry:
    return RiverReachGeometry(
        reach_id=reach_id,
        length_m=100.0,
        bottom_width_m=width_m,
        side_slope_hv=0.0,
        bankfull_depth_m=2.0,
    )


def _linear_reference_case(runoff_values: tuple[float, float, float]):
    elevation = RasterLayer("elevation", "elevation", "m", ((3.0, 2.0, 1.0),))
    runoff = RasterLayer("runoff", "runoff", "mm", (runoff_values,))
    return integrate_river_accounting(
        elevation,
        runoff,
        cell_size_m=10.0,
        reach_cells=(("main", ((0, 2),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(_reach_geometry("main"),),
        states=(RiverReachState("main", 0.0),),
        reach_outflow_volumes_m3=(("main", 0.0),),
    )


@pytest.mark.parametrize(
    ("rainfall_pattern", "expected_volume_m3"),
    [
        ((1.0, 2.0, 3.0), 0.6),
        ((3.0, 2.0, 1.0), 0.6),
        ((2.0, 4.0, 6.0), 1.2),
    ],
)
def test_rainfall_reference_cases_preserve_runoff_volume(
    rainfall_pattern, expected_volume_m3
):
    result = _linear_reference_case(rainfall_pattern)

    assert result.assigned_runoff_volume_m3 == pytest.approx(expected_volume_m3)
    assert result.unassigned_runoff_volume_m3 == pytest.approx(0.0)
    assert dict(result.reach_results)["main"].inflow_volume_m3 == pytest.approx(
        expected_volume_m3
    )
    assert result.whole_network_balance_error_m3 == pytest.approx(0.0)


def test_equal_total_rainfall_with_different_spatial_patterns_has_equal_total_inflow():
    west_weighted = _linear_reference_case((3.0, 2.0, 1.0))
    east_weighted = _linear_reference_case((1.0, 2.0, 3.0))

    assert west_weighted.assigned_runoff_volume_m3 == pytest.approx(
        east_weighted.assigned_runoff_volume_m3
    )
    assert dict(west_weighted.reach_results)["main"].inflow_volume_m3 == pytest.approx(
        dict(east_weighted.reach_results)["main"].inflow_volume_m3
    )


def test_two_tributary_reference_case_routes_distinct_rainfall_inputs_once():
    elevation = RasterLayer("elevation", "elevation", "m", ((5.0, 4.0, 3.0, 2.0, 1.0),))
    runoff = RasterLayer("runoff", "runoff", "mm", ((2.0, 0.0, 5.0, 0.0, 3.0),))
    result = integrate_river_accounting(
        elevation,
        runoff,
        cell_size_m=10.0,
        reach_cells=(
            ("west", ((0, 1),)),
            ("east", ((0, 3),)),
            ("main", ((0, 4),)),
        ),
        reaches=(
            RiverReachLink("west", "main"),
            RiverReachLink("east", "main"),
            RiverReachLink("main"),
        ),
        geometries=(
            _reach_geometry("west"),
            _reach_geometry("east"),
            _reach_geometry("main"),
        ),
        states=(
            RiverReachState("west", 0.0),
            RiverReachState("east", 0.0),
            RiverReachState("main", 0.0),
        ),
        reach_outflow_volumes_m3=(
            ("west", 0.1),
            ("east", 0.2),
            ("main", 0.1),
        ),
    )

    by_id = dict(result.reach_results)
    assert by_id["west"].inflow_volume_m3 == pytest.approx(0.2)
    assert by_id["east"].inflow_volume_m3 == pytest.approx(0.5)
    assert by_id["main"].inflow_volume_m3 == pytest.approx(0.6)
    assert result.assigned_runoff_volume_m3 == pytest.approx(1.0)
    assert result.terminal_export_volume_m3 == pytest.approx(0.1)
    assert result.final_reach_storage_m3 == pytest.approx(0.9)
    assert result.whole_network_balance_error_m3 == pytest.approx(0.0)


def test_channel_geometry_sensitivity_changes_bankfull_exceedance():
    narrow = partition_channel_overbank(
        _reach_geometry("narrow", width_m=4.0), RiverReachState("narrow", 1200.0)
    )
    wide = partition_channel_overbank(
        _reach_geometry("wide", width_m=8.0), RiverReachState("wide", 1200.0)
    )

    assert narrow.bankfull_storage_m3 == pytest.approx(800.0)
    assert narrow.overbank_volume_m3 == pytest.approx(400.0)
    assert wide.bankfull_storage_m3 == pytest.approx(1600.0)
    assert wide.overbank_volume_m3 == pytest.approx(0.0)


@pytest.mark.parametrize(
    ("outflow_m3", "expected_storage_m3"),
    [(0.1, 2.5), (0.4, 2.2)],
)
def test_explicit_channel_outflow_sensitivity_is_conservative(
    outflow_m3, expected_storage_m3
):
    elevation = RasterLayer("elevation", "elevation", "m", ((3.0, 2.0, 1.0),))
    runoff = RasterLayer("runoff", "runoff", "mm", ((1.0, 2.0, 3.0),))
    result = integrate_river_accounting(
        elevation,
        runoff,
        cell_size_m=10.0,
        reach_cells=(("main", ((0, 2),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(_reach_geometry("main"),),
        states=(RiverReachState("main", 2.0),),
        reach_outflow_volumes_m3=(("main", outflow_m3),),
    )

    assert result.final_reach_storage_m3 == pytest.approx(expected_storage_m3)
    assert result.terminal_export_volume_m3 == pytest.approx(outflow_m3)
    assert result.whole_network_balance_error_m3 == pytest.approx(0.0)


@pytest.mark.parametrize(
    ("drainage_m3", "expected_storage_m3"),
    [(0.0, 0.6), (0.2, 0.4), (0.4, 0.2)],
)
def test_floodplain_drainage_sensitivity_is_conservative(
    drainage_m3, expected_storage_m3
):
    elevation = RasterLayer("elevation", "elevation", "m", ((0.0, 1.0, 2.0),))
    state = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        ((0.0, 0.0, 0.0),),
    )
    result = advance_floodplain_storage(
        elevation,
        state,
        ((0, 0), (0, 1), (0, 2)),
        cell_size_m=10.0,
        incoming_volume_m3=0.6,
        drainage_volume_m3=drainage_m3,
    )

    assert result.final_storage_m3 == pytest.approx(expected_storage_m3)
    assert result.drainage_volume_m3 == pytest.approx(drainage_m3)
    assert result.balance_error_m3 == pytest.approx(0.0, abs=1e-12)
