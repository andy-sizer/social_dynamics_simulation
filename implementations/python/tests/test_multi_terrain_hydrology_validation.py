"""Multi-terrain deterministic validation for conservative D8 runoff routing."""

import pytest

from social_dynamics_simulation.geography.hydrology.surface_runoff import (
    route_surface_runoff,
)
from social_dynamics_simulation.geography.world import RasterLayer


def _layer(layer_id, semantic, unit, values):
    return RasterLayer(
        layer_id,
        semantic,
        unit,
        tuple(tuple(row) for row in values),
    )


def _route(elevation_values, runoff_values, *, boundary_outlets=False):
    return route_surface_runoff(
        _layer("elevation", "elevation", "m", elevation_values),
        _layer("runoff", "runoff", "mm", runoff_values),
        cell_size_m=10.0,
        boundary_cells_are_outlets=boundary_outlets,
    )


def test_convergent_valley_routes_all_cell_runoff_to_one_interior_sink():
    elevation = (
        (9.0, 8.0, 7.0, 8.0, 9.0),
        (8.0, 5.0, 4.0, 5.0, 8.0),
        (7.0, 4.0, 0.0, 4.0, 7.0),
        (8.0, 5.0, 4.0, 5.0, 8.0),
        (9.0, 8.0, 7.0, 8.0, 9.0),
    )
    runoff = tuple(tuple(1.0 for _ in row) for row in elevation)

    result = _route(elevation, runoff)

    assert result.sink_cells == ((2, 2),)
    assert result.outlet_cells == ()
    assert result.accumulated_volume_m3[2][2] == pytest.approx(2.5)
    assert result.retained_surface_water.values[2][2] == pytest.approx(25.0)
    assert result.input_volume_m3 == pytest.approx(2.5)
    assert result.retained_volume_m3 == pytest.approx(2.5)
    assert result.outlet_volume_m3 == 0.0
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_no_data_barrier_separates_two_valid_terrain_components():
    elevation = ((5.0, 4.0, None, 4.0, 5.0),)
    runoff = ((2.0, 3.0, None, 7.0, 11.0),)

    result = _route(elevation, runoff)

    assert result.downstream_cells == (((0, 1), None, None, None, (0, 3)),)
    assert result.sink_cells == ((0, 1), (0, 3))
    assert result.retained_surface_water.values == ((0.0, 5.0, None, 18.0, 0.0),)
    assert result.input_volume_m3 == pytest.approx(2.3)
    assert result.retained_volume_m3 == pytest.approx(2.3)
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_low_gradient_terrain_retains_water_at_local_minima_without_losing_volume():
    elevation = (
        (3.0, 3.0, 3.0, 3.0, 3.0),
        (3.0, 2.0, 2.0, 2.0, 3.0),
        (3.0, 2.0, 1.0, 2.0, 3.0),
        (3.0, 2.0, 2.0, 2.0, 3.0),
        (3.0, 3.0, 3.0, 3.0, 3.0),
    )
    runoff = (
        (0.0, 0.0, 0.0, 0.0, 0.0),
        (0.0, 1.0, 2.0, 3.0, 0.0),
        (0.0, 4.0, 5.0, 6.0, 0.0),
        (0.0, 7.0, 8.0, 9.0, 0.0),
        (0.0, 0.0, 0.0, 0.0, 0.0),
    )

    result = _route(elevation, runoff)

    assert result.sink_cells == ((2, 2),)
    assert result.accumulated_volume_m3[2][2] == pytest.approx(4.5)
    assert result.retained_volume_m3 == pytest.approx(4.5)
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_boundary_outlet_exports_accumulated_valley_runoff():
    elevation = (
        (10.0, 10.0, 10.0, 10.0, 10.0),
        (10.0, 20.0, 20.0, 20.0, 10.0),
        (10.0, 20.0, 30.0, 20.0, 10.0),
        (10.0, 20.0, 20.0, 20.0, 10.0),
        (10.0, 10.0, 10.0, 10.0, 10.0),
    )
    runoff = tuple(
        tuple(1.0 if (row, column) == (2, 2) else 0.0 for column in range(5))
        for row in range(5)
    )

    result = _route(elevation, runoff, boundary_outlets=True)

    assert result.retained_volume_m3 == 0.0
    assert result.outlet_volume_m3 == pytest.approx(0.1)
    assert result.input_volume_m3 == pytest.approx(0.1)
    assert result.balance_error_m3 == pytest.approx(0.0)
    assert result.outlet_cells


def test_repeated_multi_terrain_run_is_bitwise_deterministic():
    elevation = (
        (9.0, 8.0, 7.0, 8.0, 9.0),
        (8.0, 5.0, 4.0, 5.0, 8.0),
        (7.0, 4.0, 0.0, 4.0, 7.0),
        (8.0, 5.0, 4.0, 5.0, 8.0),
        (9.0, 8.0, 7.0, 8.0, 9.0),
    )
    runoff = tuple(
        tuple(float(row + column + 1) for column in range(5)) for row in range(5)
    )

    first = _route(elevation, runoff)
    second = _route(elevation, runoff)

    assert first == second
    assert first.balance_error_m3 == pytest.approx(0.0)
    assert first.retained_volume_m3 + first.outlet_volume_m3 == pytest.approx(
        first.input_volume_m3
    )
