""""Contract tests for the first V3 canonical in-memory geography."""

import pytest

from geography_world import (
    GeographicFeature,
    GridSpec,
    RasterLayer,
    World,
    build_demo_world,
)


def test_demo_world_is_deterministic_and_contains_contrasting_terrain() -> None:
    first = build_demo_world()
    second = build_demo_world()

    assert first == second
    assert first.grid.rows == 9
    assert first.grid.columns == 12
    assert min(value for row in first.elevation.values for value in row) < 25
    assert max(value for row in first.elevation.values for value in row) > 65
    assert {feature.feature_type for feature in first.features} == {"river", "lake"}


def test_grid_cell_centres_use_declared_metric_geometry() -> None:
    grid = GridSpec(rows=2, columns=3, cell_size_m=100, origin_x_m=10, origin_y_m=20)

    assert grid.cell_centre((1, 2)) == (260.0, 170.0)
    assert grid.contains((0, 0))
    assert not grid.contains((2, 0))
    with pytest.raises(IndexError):
        grid.cell_centre((2, 0))


def test_raster_preserves_no_data_instead_of_treating_it_as_zero() -> None:
    raster = RasterLayer(
        layer_id="soil",
        semantic="soil_moisture",
        unit="mm",
        values=((0.0, None),),
    )

    assert raster.sample((0, 0)) == 0.0
    assert raster.sample((0, 1)) is None


@pytest.mark.parametrize(
    "values",
    [
        (),
        ((1.0,), (1.0, 2.0)),
        ((float("nan"),),),
        ((True,),),
    ],
)
def test_raster_rejects_invalid_shapes_and_values(
    values: tuple[tuple[object, ...], ...],
) -> None:
    with pytest.raises(ValueError):
        RasterLayer("bad", "elevation", "m", values)  # type: ignore[arg-type]


def test_world_rejects_elevation_shape_mismatch() -> None:
    grid = GridSpec(rows=1, columns=1, cell_size_m=1)
    raster = RasterLayer("elevation", "elevation", "m", ((1.0, 2.0),))

    with pytest.raises(ValueError, match="shape"):
        World("bad-world", grid, raster, ())


def test_world_rejects_features_outside_grid_and_duplicate_ids() -> None:
    grid = GridSpec(rows=1, columns=1, cell_size_m=1)
    raster = RasterLayer("elevation", "elevation", "m", ((1.0,),))
    outside = GeographicFeature("river", "river", ((1, 0),))

    with pytest.raises(ValueError, match="outside"):
        World("bad-world", grid, raster, (outside,))

    first = GeographicFeature("same", "river", ((0, 0),))
    second = GeographicFeature("same", "lake", ((0, 0),))
    with pytest.raises(ValueError, match="unique"):
        World("bad-world", grid, raster, (first, second))
