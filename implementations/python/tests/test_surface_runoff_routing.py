"""Tests for conservative D8 surface-runoff routing."""

import pytest

from social_dynamics_simulation.geography.hydrology.surface_runoff import (
    route_surface_runoff,
)
from social_dynamics_simulation.geography.world import RasterLayer


def layer(layer_id, semantic, unit, values):
    return RasterLayer(
        layer_id,
        semantic,
        unit,
        tuple(tuple(row) for row in values),
    )


def test_downhill_chain_accumulates_depth_at_interior_sink_and_conserves_volume():
    elevation = layer("elevation", "elevation", "m", [[30.0, 20.0, 10.0]])
    runoff = layer("runoff", "runoff", "mm", [[1.0, 1.0, 1.0]])

    result = route_surface_runoff(elevation, runoff, cell_size_m=10.0)

    assert result.downstream_cells == (((0, 1), (0, 2), None),)
    assert result.sink_cells == ((0, 2),)
    assert result.outlet_cells == ()
    assert result.retained_surface_water.values[0] == pytest.approx((0.0, 0.0, 3.0))
    assert result.accumulated_volume_m3[0] == pytest.approx((0.1, 0.2, 0.3))
    assert result.input_volume_m3 == pytest.approx(0.3)
    assert result.retained_volume_m3 == pytest.approx(0.3)
    assert result.outlet_volume_m3 == 0.0
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_explicit_boundary_outlet_exports_accumulated_volume():
    elevation = layer(
        "elevation",
        "elevation",
        "m",
        [[10.0, 10.0, 10.0], [10.0, 30.0, 10.0], [10.0, 10.0, 10.0]],
    )
    runoff = layer(
        "runoff",
        "runoff",
        "mm",
        [[0.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 0.0]],
    )

    result = route_surface_runoff(
        elevation,
        runoff,
        cell_size_m=10.0,
        boundary_cells_are_outlets=True,
    )

    assert (0, 0) in result.outlet_cells
    assert result.downstream_cells[0][0] is None
    assert result.downstream_cells[1][1] == (0, 1)
    assert (0, 1) in result.outlet_cells
    assert result.retained_volume_m3 == 0.0
    assert result.outlet_volume_m3 == pytest.approx(result.input_volume_m3)
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_no_data_cells_remain_null_and_block_routing():
    elevation = layer("elevation", "elevation", "m", [[30.0, None, 10.0]])
    runoff = layer("runoff", "runoff", "mm", [[1.0, None, 1.0]])

    result = route_surface_runoff(elevation, runoff, cell_size_m=10.0)

    assert result.retained_surface_water.values == ((1.0, None, 1.0),)
    assert result.accumulated_volume_m3 == ((0.1, None, 0.1),)
    assert result.sink_cells == ((0, 0), (0, 2))


def test_diagonal_flow_uses_distance_adjusted_steepest_gradient():
    elevation = layer(
        "elevation",
        "elevation",
        "m",
        [[20.0, 19.0], [18.0, 0.0]],
    )
    runoff = layer("runoff", "runoff", "mm", [[1.0, 0.0], [0.0, 0.0]])

    result = route_surface_runoff(elevation, runoff, cell_size_m=10.0)

    assert result.downstream_cells[0][0] == (1, 1)


def test_invalid_units_shape_negative_depth_and_unsupported_no_data_are_rejected():
    elevation = layer("elevation", "elevation", "m", [[2.0, 1.0]])
    with pytest.raises(ValueError, match="semantic 'runoff'"):
        route_surface_runoff(
            elevation,
            layer("rain", "rainfall", "mm", [[1.0, 1.0]]),
            cell_size_m=10.0,
        )
    with pytest.raises(ValueError, match="dimensions"):
        route_surface_runoff(
            elevation,
            layer("runoff", "runoff", "mm", [[1.0]]),
            cell_size_m=10.0,
        )
    with pytest.raises(ValueError, match="non-negative"):
        route_surface_runoff(
            elevation,
            layer("runoff", "runoff", "mm", [[1.0, -1.0]]),
            cell_size_m=10.0,
        )
    with pytest.raises(ValueError, match="null where elevation is no-data"):
        route_surface_runoff(
            layer("elevation", "elevation", "m", [[None, 1.0]]),
            layer("runoff", "runoff", "mm", [[1.0, 0.0]]),
            cell_size_m=10.0,
        )
    with pytest.raises(ValueError, match="finite and positive"):
        route_surface_runoff(
            elevation, layer("runoff", "runoff", "mm", [[0, 0]]), cell_size_m=0
        )
