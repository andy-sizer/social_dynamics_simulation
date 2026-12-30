"""Tests for conservative river-channel/floodplain volume exchange."""

import pytest

from social_dynamics_simulation.environment.water.floodplain_exchange import (
    advance_floodplain_storage,
    bankfull_storage_volume_m3,
    partition_channel_overbank,
)
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from social_dynamics_simulation.geography.world import RasterLayer


def channel(**overrides):
    values = dict(
        reach_id="main",
        length_m=100.0,
        bottom_width_m=4.0,
        side_slope_hv=1.0,
        bankfull_depth_m=2.0,
    )
    values.update(overrides)
    return RiverReachGeometry(**values)


def floodplain(ground, depths=None):
    rows, columns = len(ground), len(ground[0])
    if depths is None:
        depths = tuple(tuple(0.0 for _ in range(columns)) for _ in range(rows))
    elevation = RasterLayer("elevation", "elevation", "m", tuple(map(tuple, ground)))
    state_values = [[None for _ in range(columns)] for _ in range(rows)]
    for row, values in enumerate(depths):
        for column, value in enumerate(values):
            state_values[row][column] = value
    state = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        tuple(tuple(row) for row in state_values),
    )
    cells = tuple((r, c) for r in range(rows) for c in range(columns))
    return elevation, state, cells


def test_bankfull_storage_uses_trapezoidal_channel_geometry():
    assert bankfull_storage_volume_m3(channel()) == pytest.approx(1200.0)


def test_channel_storage_is_partitioned_at_bankfull():
    geometry = channel()
    result = partition_channel_overbank(geometry, RiverReachState("main", 1350.0))
    assert result.bankfull_storage_m3 == pytest.approx(1200.0)
    assert result.channel_state.stored_volume_m3 == pytest.approx(1200.0)
    assert result.overbank_volume_m3 == pytest.approx(150.0)


def test_below_bankfull_storage_has_no_overbank_volume():
    result = partition_channel_overbank(channel(), RiverReachState("main", 500.0))
    assert result.channel_state.stored_volume_m3 == pytest.approx(500.0)
    assert result.overbank_volume_m3 == 0.0


def test_floodplain_inundation_spreads_across_equal_elevation_cells():
    elevation, state, cells = floodplain(((1.0, 1.0),))
    result = advance_floodplain_storage(
        elevation, state, cells, cell_size_m=10.0, incoming_volume_m3=2.0
    )
    assert result.state.values[0] == pytest.approx((0.01, 0.01))
    assert result.water_surface_elevation_m == pytest.approx(1.01)
    assert result.inundated_cells == ((0, 0), (0, 1))
    assert result.final_storage_m3 == pytest.approx(2.0)
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_hypsometric_solution_inundates_low_cells_before_high_cells():
    elevation, state, cells = floodplain(((0.0, 1.0),))
    result = advance_floodplain_storage(
        elevation, state, cells, cell_size_m=10.0, incoming_volume_m3=50.0
    )
    assert result.state.values == ((0.5, 0.0),)
    assert result.water_surface_elevation_m == pytest.approx(0.5)
    assert result.inundated_cells == ((0, 0),)
    assert result.final_storage_m3 == pytest.approx(50.0)


def test_floodplain_storage_carries_over_and_drains_conservatively():
    elevation, state, cells = floodplain(((0.0, 0.0),))
    first = advance_floodplain_storage(
        elevation, state, cells, cell_size_m=10.0, incoming_volume_m3=2.0
    )
    second = advance_floodplain_storage(
        elevation,
        first.state,
        cells,
        cell_size_m=10.0,
        incoming_volume_m3=1.0,
        drainage_volume_m3=1.5,
    )
    assert first.final_storage_m3 == pytest.approx(2.0)
    assert second.initial_storage_m3 == pytest.approx(2.0)
    assert second.final_storage_m3 == pytest.approx(1.5)
    assert second.balance_error_m3 == pytest.approx(0.0)


def test_zero_water_has_no_surface_elevation_or_inundated_cells():
    elevation, state, cells = floodplain(((2.0, 3.0),))
    result = advance_floodplain_storage(
        elevation, state, cells, cell_size_m=10.0, incoming_volume_m3=0.0
    )
    assert result.water_surface_elevation_m is None
    assert result.inundated_cells == ()
    assert result.final_storage_m3 == 0.0


def test_minimum_depth_threshold_changes_reported_extent_not_storage():
    elevation, state, cells = floodplain(((0.0, 0.0),))
    result = advance_floodplain_storage(
        elevation,
        state,
        cells,
        cell_size_m=10.0,
        incoming_volume_m3=2.0,
        minimum_inundation_depth_m=0.015,
    )
    assert result.inundated_cells == ()
    assert result.final_storage_m3 == pytest.approx(2.0)


def test_drainage_cannot_exceed_available_water():
    elevation, state, cells = floodplain(((0.0,),))
    with pytest.raises(ValueError, match="cannot exceed available"):
        advance_floodplain_storage(
            elevation,
            state,
            cells,
            cell_size_m=10.0,
            incoming_volume_m3=1.0,
            drainage_volume_m3=1.1,
        )


def test_no_data_cells_and_non_floodplain_cells_are_not_silently_zeroed():
    elevation = RasterLayer("elevation", "elevation", "m", ((0.0, 1.0),))
    state = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        ((0.0, None),),
    )
    result = advance_floodplain_storage(
        elevation, state, ((0, 0),), cell_size_m=10.0, incoming_volume_m3=1.0
    )
    assert result.state.values == ((0.01, None),)


@pytest.mark.parametrize("value", [True, -1.0, float("nan"), float("inf")])
def test_incoming_volume_must_be_finite_nonnegative(value):
    elevation, state, cells = floodplain(((0.0,),))
    with pytest.raises(ValueError, match="incoming_volume_m3"):
        advance_floodplain_storage(
            elevation, state, cells, cell_size_m=10.0, incoming_volume_m3=value
        )


def test_channel_partition_requires_matching_reach_id():
    with pytest.raises(ValueError, match="reach_id must match"):
        partition_channel_overbank(channel(), RiverReachState("other", 1.0))
