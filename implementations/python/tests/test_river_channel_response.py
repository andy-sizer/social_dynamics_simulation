"""Tests for explicit-input river-reach storage and stage response."""

import math

import pytest

from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
    advance_river_reach,
)


def geometry(**overrides):
    values = {
        "reach_id": "reach-a",
        "length_m": 100.0,
        "bottom_width_m": 4.0,
        "side_slope_hv": 1.0,
        "bankfull_depth_m": 2.0,
    }
    values.update(overrides)
    return RiverReachGeometry(**values)


def test_empty_reach_has_zero_stage():
    result = advance_river_reach(
        geometry(), RiverReachState("reach-a", 0.0), inflow_volume_m3=0.0
    )
    assert result.water_depth_m == 0.0
    assert result.bankfull_exceedance_m == 0.0
    assert result.state.stored_volume_m3 == 0.0


def test_rectangular_channel_depth_matches_volume_geometry():
    channel = geometry(side_slope_hv=0.0)
    result = advance_river_reach(
        channel, RiverReachState("reach-a", 0.0), inflow_volume_m3=800.0
    )
    assert result.water_depth_m == pytest.approx(2.0)
    assert result.bankfull_exceedance_m == pytest.approx(0.0)


def test_trapezoidal_channel_depth_inverts_cross_section_area():
    channel = geometry()
    depth = 1.5
    cross_section_area = 4.0 * depth + depth * depth
    volume = cross_section_area * channel.length_m
    result = advance_river_reach(
        channel, RiverReachState("reach-a", 0.0), inflow_volume_m3=volume
    )
    assert result.water_depth_m == pytest.approx(depth)


def test_inflow_and_outflow_conserve_reach_storage():
    result = advance_river_reach(
        geometry(),
        RiverReachState("reach-a", 120.0),
        inflow_volume_m3=80.0,
        outflow_volume_m3=50.0,
    )
    assert result.state.stored_volume_m3 == pytest.approx(150.0)
    assert 120.0 + 80.0 == pytest.approx(150.0 + 50.0)
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_bankfull_exceedance_is_reported_without_claiming_flood_extent():
    channel = geometry(bankfull_depth_m=1.0, side_slope_hv=0.0)
    result = advance_river_reach(
        channel, RiverReachState("reach-a", 0.0), inflow_volume_m3=800.0
    )
    assert result.water_depth_m == pytest.approx(2.0)
    assert result.bankfull_exceedance_m == pytest.approx(1.0)


def test_outflow_cannot_exceed_available_water():
    with pytest.raises(ValueError, match="cannot exceed available water"):
        advance_river_reach(
            geometry(),
            RiverReachState("reach-a", 10.0),
            inflow_volume_m3=2.0,
            outflow_volume_m3=12.1,
        )


def test_geometry_and_state_must_refer_to_same_reach():
    with pytest.raises(ValueError, match="reach_id must match"):
        advance_river_reach(
            geometry(), RiverReachState("reach-b", 0.0), inflow_volume_m3=1.0
        )


@pytest.mark.parametrize("value", [True, -1.0, float("nan"), float("inf")])
def test_inflow_must_be_finite_nonnegative_number(value):
    with pytest.raises(ValueError, match="inflow_volume_m3"):
        advance_river_reach(
            geometry(), RiverReachState("reach-a", 0.0), inflow_volume_m3=value
        )


def test_side_slope_depth_solution_is_finite_for_large_volume():
    result = advance_river_reach(
        geometry(side_slope_hv=2.0),
        RiverReachState("reach-a", 0.0),
        inflow_volume_m3=1e12,
    )
    assert math.isfinite(result.water_depth_m)
    assert result.water_depth_m > 0.0


@pytest.mark.parametrize(
    "field,value",
    [
        ("length_m", 0.0),
        ("bottom_width_m", -1.0),
        ("bankfull_depth_m", float("nan")),
        ("side_slope_hv", float("inf")),
    ],
)
def test_geometry_rejects_invalid_dimensions(field, value):
    with pytest.raises(ValueError):
        geometry(**{field: value})


@pytest.mark.parametrize("value", [True, -0.1, float("nan"), float("inf")])
def test_state_rejects_invalid_stored_volume(value):
    with pytest.raises(ValueError, match="stored_volume_m3"):
        RiverReachState("reach-a", value)


@pytest.mark.parametrize("value", [True, -0.1, float("nan"), float("inf")])
def test_outflow_must_be_finite_nonnegative_number(value):
    with pytest.raises(ValueError, match="outflow_volume_m3"):
        advance_river_reach(
            geometry(),
            RiverReachState("reach-a", 1.0),
            inflow_volume_m3=1.0,
            outflow_volume_m3=value,
        )
