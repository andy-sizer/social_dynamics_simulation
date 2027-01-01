"""Tests for experimental least-cost drainage breaching."""

import pytest

from social_dynamics_simulation.geography.hydrology.breaching import (
    breach_depressions_d8,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer


def _pit():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    elevation = RasterLayer(
        "dem",
        "elevation",
        "m",
        (
            (10.0, 10.0, 10.0, 10.0, 10.0),
            (10.0, 8.0, 8.0, 8.0, 10.0),
            (10.0, 8.0, 0.0, 8.0, 10.0),
            (10.0, 8.0, 8.0, 8.0, 10.0),
            (10.0, 10.0, 10.0, 10.0, 10.0),
        ),
    )
    return grid, elevation


def test_breaching_creates_descending_path_from_enclosed_pit():
    grid, elevation = _pit()
    result = breach_depressions_d8(elevation, grid)
    assert result.sink_cells_before == ((2, 2),)
    assert len(result.breached_paths) == 1
    path = result.breached_paths[0]
    assert path[0] == (2, 2)
    assert path[-1][0] in (0, 4) or path[-1][1] in (0, 4)
    assert result.breached_cell_count > 0
    assert result.maximum_cut_depth_m > 0
    assert result.total_cut_volume_m3 > 0
    assert result.search_visited_cell_count == 25
    for source, target in zip(path, path[1:], strict=False):
        assert (
            result.conditioned_elevation.values[target[0]][target[1]]
            < result.conditioned_elevation.values[source[0]][source[1]]
        )


def test_breaching_respects_cut_limit_and_leaves_sink_intact():
    grid, elevation = _pit()
    result = breach_depressions_d8(elevation, grid, maximum_cut_depth_m=0.0)
    assert result.breached_paths == ()
    assert result.conditioned_elevation.values == elevation.values
    assert result.downstream_cells[2][2] is None


def test_breaching_does_not_cross_or_modify_nodata_components():
    grid = GridSpec(rows=5, columns=5, cell_size_m=100.0)
    values = (
        (None, None, None, None, None),
        (None, 5.0, 5.0, None, None),
        (None, 5.0, 0.0, None, None),
        (None, 5.0, 5.0, None, None),
        (None, None, None, None, None),
    )
    elevation = RasterLayer("dem", "elevation", "m", values)
    result = breach_depressions_d8(elevation, grid)
    assert result.sink_cells_before == ((2, 2),)
    assert result.breached_paths == ()
    assert result.conditioned_elevation.values == values
    assert result.cut_depth_m.values[0][0] is None
    assert result.search_visited_cell_count == 0


def test_breaching_is_deterministic_and_preserves_source_layer():
    grid = GridSpec(rows=5, columns=5, cell_size_m=50.0)
    elevation = RasterLayer(
        "dem",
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
    first = breach_depressions_d8(elevation, grid)
    second = breach_depressions_d8(elevation, grid)
    assert first == second
    assert elevation.values[2][2] == 5.0


def test_breaching_validates_parameters_and_grid():
    grid = GridSpec(rows=2, columns=2, cell_size_m=10.0)
    elevation = RasterLayer("dem", "elevation", "m", ((1.0, 1.0), (1.0, 1.0)))
    for invalid in (True, 0.0, -1.0, float("inf"), float("nan")):
        with pytest.raises(ValueError, match="minimum_drop_m"):
            breach_depressions_d8(elevation, grid, minimum_drop_m=invalid)
    for invalid in (True, -1.0, float("inf"), float("nan")):
        with pytest.raises(ValueError, match="maximum_cut_depth_m"):
            breach_depressions_d8(elevation, grid, maximum_cut_depth_m=invalid)
    with pytest.raises(ValueError, match="dimensions"):
        breach_depressions_d8(RasterLayer("dem", "elevation", "m", ((1.0,),)), grid)


def test_shared_search_handles_multiple_sink_plateaus_in_one_grid_pass():
    grid = GridSpec(rows=7, columns=7, cell_size_m=100.0)
    values = tuple(
        tuple(
            20.0
            if row in (0, 6) or column in (0, 6)
            else 0.0
            if (row, column) in {(2, 2), (4, 4)}
            else 10.0
            for column in range(7)
        )
        for row in range(7)
    )
    elevation = RasterLayer("dem", "elevation", "m", values)
    result = breach_depressions_d8(elevation, grid)
    reference = breach_depressions_d8(
        elevation, grid, maximum_cut_depth_m=1_000_000.0, include_paths=False
    )
    assert result.sink_cells_before == ((2, 2), (4, 4))
    assert len(result.breached_paths) == 2
    assert result.breached_path_count == 2
    assert result.conditioned_elevation.values == reference.conditioned_elevation.values
    assert result.cut_depth_m.values == reference.cut_depth_m.values
    # One shared search settles each valid cell once, not once per sink.
    assert result.search_visited_cell_count == 49


def test_breaching_without_path_materialization_preserves_conditioned_result():
    grid, elevation = _pit()
    with_paths = breach_depressions_d8(elevation, grid)
    without_paths = breach_depressions_d8(elevation, grid, include_paths=False)
    assert without_paths.breached_paths == ()
    assert without_paths.paths_included is False
    assert without_paths.breached_path_count == len(with_paths.breached_paths)
    assert without_paths.conditioned_elevation == with_paths.conditioned_elevation
    assert without_paths.cut_depth_m == with_paths.cut_depth_m


def test_breaching_without_paths_preserves_cut_depth_limit_behaviour():
    grid, elevation = _pit()
    result = breach_depressions_d8(
        elevation, grid, maximum_cut_depth_m=0.0, include_paths=False
    )
    assert result.breached_paths == ()
    assert result.breached_path_count == 0
    assert result.conditioned_elevation.values == elevation.values


def test_breaching_rejects_non_boolean_path_materialization_option():
    grid, elevation = _pit()
    with pytest.raises(ValueError, match="include_paths"):
        breach_depressions_d8(elevation, grid, include_paths=1)
