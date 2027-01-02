"""Tests for Priority-Flood depression conditioning and D8 flat routing."""

# ruff: noqa: I001

import pytest

from social_dynamics_simulation.geography.hydrology.priority_flood import (
    priority_flood_condition_d8,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer
from social_dynamics_simulation.geography.hydrology.d8_validation import (
    derive_d8_channel_candidates,
)


def test_priority_flood_fills_closed_pit_to_lowest_spill_level():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (20.0, 20.0, 5.0, 20.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 10.0, 0.0, 10.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 20.0, 20.0, 20.0, 20.0),
        ),
    )

    result = priority_flood_condition_d8(elevation, grid)

    assert result.conditioned_elevation.values[2][2] == pytest.approx(10.0)
    assert result.fill_depth_m.values[2][2] == pytest.approx(10.0)
    assert result.filled_cell_count == 1
    assert result.maximum_fill_depth_m == pytest.approx(10.0)
    assert result.closed_component_root_cells == ()
    assert result.downstream_cells[2][2] is not None


def test_priority_flood_resolves_flat_cells_without_elevation_epsilon():
    grid = GridSpec(rows=5, columns=5, cell_size_m=50.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (9.0, 9.0, 0.0, 9.0, 9.0),
            (9.0, 5.0, 5.0, 5.0, 9.0),
            (9.0, 5.0, 5.0, 5.0, 9.0),
            (9.0, 5.0, 5.0, 5.0, 9.0),
            (9.0, 9.0, 9.0, 9.0, 9.0),
        ),
    )

    result = priority_flood_condition_d8(elevation, grid)

    assert result.conditioned_elevation.values == elevation.values
    assert result.filled_cell_count == 0
    assert result.maximum_fill_depth_m == 0.0
    assert result.downstream_cells[2][2] is not None
    valid = frozenset((row, column) for row in range(5) for column in range(5))
    graph = derive_d8_channel_candidates(
        result.downstream_cells,
        valid,
        grid,
        minimum_contributing_area_km2=0.001,
    )
    assert graph.valid_cell_count == 25


def test_priority_flood_keeps_nodata_and_reports_closed_components():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    values = [[None for _ in range(5)] for _ in range(5)]
    values[1][1] = 7.0
    values[1][2] = 7.0
    values[2][1] = 7.0
    values[2][2] = 6.0
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        tuple(tuple(row) for row in values),
    )

    result = priority_flood_condition_d8(elevation, grid)

    assert result.closed_component_root_cells == ((2, 2),)
    assert result.downstream_cells[2][2] is None
    assert result.conditioned_elevation.values[0][0] is None
    assert result.fill_depth_m.values[0][0] is None
    assert result.downstream_cells[1][1] == (2, 2)
    assert result.conditioned_elevation.values[1][1] == pytest.approx(7.0)


def test_priority_flood_is_deterministic_and_preserves_source_layer():
    grid = GridSpec(rows=4, columns=4, cell_size_m=25.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (8.0, 8.0, 8.0, 8.0),
            (8.0, 2.0, 2.0, 8.0),
            (8.0, 2.0, 1.0, 8.0),
            (8.0, 8.0, 8.0, 8.0),
        ),
    )

    first = priority_flood_condition_d8(elevation, grid)
    second = priority_flood_condition_d8(elevation, grid)

    assert first == second
    assert elevation.values[2][2] == 1.0
    assert first.conditioned_elevation.values[2][2] >= 1.0


def test_priority_flood_validates_grid_and_elevation_contract():
    grid = GridSpec(rows=2, columns=2, cell_size_m=10.0)
    elevation = RasterLayer(
        "not-elevation", "temperature", "C", ((1.0, 1.0), (1.0, 1.0))
    )

    with pytest.raises(ValueError, match="semantic"):
        priority_flood_condition_d8(elevation, grid)
    with pytest.raises(ValueError, match="dimensions"):
        priority_flood_condition_d8(
            RasterLayer("elevation", "elevation", "m", ((1.0,),)), grid
        )


def test_priority_flood_respects_explicit_interior_outlet_mask():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (20.0, 20.0, 20.0, 20.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 10.0, 0.0, 10.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 20.0, 20.0, 20.0, 20.0),
        ),
    )

    result = priority_flood_condition_d8(
        elevation,
        grid,
        additional_outlet_cells=frozenset({(2, 2)}),
    )

    assert result.conditioned_elevation.values == elevation.values
    assert result.filled_cell_count == 0
    assert result.downstream_cells[2][2] is None
    assert result.downstream_cells[2][1] == (2, 2)
    assert result.explicit_outlet_cells == ((2, 2),)
    assert (2, 2) in result.outlet_cells


def test_priority_flood_rejects_invalid_explicit_outlet_masks():
    grid = GridSpec(rows=3, columns=3, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (9.0, 9.0, 9.0),
            (9.0, 5.0, 9.0),
            (9.0, 9.0, 9.0),
        ),
    )

    with pytest.raises(TypeError, match="frozenset"):
        priority_flood_condition_d8(
            elevation,
            grid,
            additional_outlet_cells={(1, 1)},
        )
    with pytest.raises(ValueError, match="in-grid"):
        priority_flood_condition_d8(
            elevation,
            grid,
            additional_outlet_cells=frozenset({(3, 1)}),
        )
    with pytest.raises(ValueError, match="valid elevation"):
        priority_flood_condition_d8(
            RasterLayer(
                "elevation",
                "elevation",
                "m",
                ((9.0, 9.0, 9.0), (9.0, None, 9.0), (9.0, 9.0, 9.0)),
            ),
            grid,
            additional_outlet_cells=frozenset({(1, 1)}),
        )


def test_priority_flood_depth_limit_retains_deep_pit_as_reported_sink():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (20.0, 20.0, 5.0, 20.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 10.0, 0.0, 10.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 20.0, 20.0, 20.0, 20.0),
        ),
    )

    result = priority_flood_condition_d8(elevation, grid, maximum_fill_depth_m=5.0)

    assert result.conditioned_elevation.values[2][2] == 0.0
    assert result.fill_depth_m.values[2][2] == 0.0
    assert result.filled_cell_count == 0
    assert result.maximum_fill_depth_m == 0.0
    assert result.depth_limited_root_cells == ((2, 2),)
    assert result.closed_component_root_cells == ()
    assert result.downstream_cells[2][2] is None
    assert result.downstream_cells[1][1] == (2, 2)


def test_priority_flood_classifies_unreached_floor_behind_blocked_cells():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (20.0, 20.0, 20.0, 20.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 10.0, 0.0, 10.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 20.0, 20.0, 20.0, 20.0),
        ),
    )

    result = priority_flood_condition_d8(elevation, grid, maximum_fill_depth_m=5.0)

    assert result.depth_limited_root_cells == ((2, 2),)
    assert result.closed_component_root_cells == ()
    assert result.downstream_cells[2][2] is None
    assert result.downstream_cells[1][1] == (2, 2)


def test_priority_flood_zero_depth_limit_disables_depression_filling():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (20.0, 20.0, 5.0, 20.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 10.0, 0.0, 10.0, 20.0),
            (20.0, 10.0, 10.0, 10.0, 20.0),
            (20.0, 20.0, 20.0, 20.0, 20.0),
        ),
    )

    result = priority_flood_condition_d8(elevation, grid, maximum_fill_depth_m=0.0)

    assert result.filled_cell_count == 0
    assert result.depth_limited_root_cells == ((2, 2),)


def test_priority_flood_rejects_invalid_depth_limit():
    grid = GridSpec(rows=2, columns=2, cell_size_m=10.0)
    elevation = RasterLayer("elevation", "elevation", "m", ((1.0, 1.0), (1.0, 1.0)))

    for invalid in (True, -1.0, float("inf"), float("nan"), "5"):
        with pytest.raises(ValueError, match="maximum_fill_depth_m"):
            priority_flood_condition_d8(elevation, grid, maximum_fill_depth_m=invalid)


def test_priority_flood_depth_limit_preserves_two_distinct_internal_minima():
    """A depth-limited connected remainder must not collapse two sinks to one."""
    grid = GridSpec(rows=7, columns=7, cell_size_m=100.0)
    values = [[20.0 for _ in range(7)] for _ in range(7)]
    for row in range(1, 6):
        for column in range(1, 6):
            values[row][column] = 1.0
    values[2][2] = 0.0
    values[4][4] = 0.0
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        tuple(tuple(row) for row in values),
    )

    result = priority_flood_condition_d8(
        elevation,
        grid,
        maximum_fill_depth_m=2.0,
    )

    assert result.depth_limited_root_cells == ((2, 2), (4, 4))
    assert result.downstream_cells[2][2] is None
    assert result.downstream_cells[4][4] is None
    assert result.downstream_cells[3][3] in {
        (2, 2),
        (4, 4),
    }


def test_priority_flood_depth_limit_keeps_a_flat_minimum_plateau_as_one_sink():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    values = [[20.0 for _ in range(5)] for _ in range(5)]
    for row in range(1, 4):
        for column in range(1, 4):
            values[row][column] = 5.0
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        tuple(tuple(row) for row in values),
    )

    result = priority_flood_condition_d8(
        elevation,
        grid,
        maximum_fill_depth_m=2.0,
    )

    assert result.depth_limited_root_cells == ((1, 1),)
    assert result.downstream_cells[1][1] is None



def test_priority_flood_routes_all_valid_cells_to_selected_boundary_outlets():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    values = [[20.0 for _ in range(5)] for _ in range(5)]
    values[2][2] = 0.0
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        tuple(tuple(row) for row in values),
    )
    selected = frozenset({(1, 0), (2, 0), (3, 0)})

    result = priority_flood_condition_d8(
        elevation,
        grid,
        boundary_outlet_cells=selected,
    )

    assert result.outlet_cells == tuple(sorted(selected))
    assert result.closed_component_root_cells == ()
    assert result.depth_limited_root_cells == ()
    assert {
        (row, column)
        for row in range(grid.rows)
        for column in range(grid.columns)
        if result.downstream_cells[row][column] is None
    } == selected


def test_priority_flood_boundary_outlet_mask_is_deterministic_for_multiple_edges():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    values = [[20.0 for _ in range(5)] for _ in range(5)]
    values[2][2] = 0.0
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        tuple(tuple(row) for row in values),
    )
    selected = frozenset({(1, 0), (2, 0), (3, 0), (1, 4), (2, 4), (3, 4)})

    first = priority_flood_condition_d8(
        elevation,
        grid,
        boundary_outlet_cells=selected,
    )
    second = priority_flood_condition_d8(
        elevation,
        grid,
        boundary_outlet_cells=selected,
    )

    assert first == second
    assert first.outlet_cells == tuple(sorted(selected))
    assert first.closed_component_root_cells == ()
    assert first.depth_limited_root_cells == ()
    assert {
        (row, column)
        for row in range(grid.rows)
        for column in range(grid.columns)
        if first.downstream_cells[row][column] is None
    } == selected


def test_priority_flood_rejects_invalid_boundary_outlet_masks():
    grid = GridSpec(rows=3, columns=3, cell_size_m=100.0)
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        (
            (9.0, 9.0, 9.0),
            (9.0, 5.0, 9.0),
            (9.0, 9.0, 9.0),
        ),
    )

    with pytest.raises(TypeError, match="frozenset"):
        priority_flood_condition_d8(
            elevation,
            grid,
            boundary_outlet_cells={(0, 0)},
        )
    with pytest.raises(ValueError, match="boundary cells"):
        priority_flood_condition_d8(
            elevation,
            grid,
            boundary_outlet_cells=frozenset({(1, 1)}),
        )
    with pytest.raises(ValueError, match="valid elevation"):
        priority_flood_condition_d8(
            RasterLayer(
                "elevation",
                "elevation",
                "m",
                ((None, 9.0, 9.0), (9.0, 5.0, 9.0), (9.0, 9.0, 9.0)),
            ),
            grid,
            boundary_outlet_cells=frozenset({(0, 0)}),
        )
