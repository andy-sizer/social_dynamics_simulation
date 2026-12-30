"""Contract and invariant tests for deterministic storm forcing."""

import pytest

from social_dynamics_simulation.environment.storms.model import (
    StormState,
    advance_storm,
    rainfall_field,
    translation_velocity_cells_per_tick,
)
from social_dynamics_simulation.geography.world import (
    RasterLayer,
    World,
    build_demo_world,
)


def test_storm_motion_is_deterministic_and_tick_based() -> None:
    storm = StormState(
        "storm-a",
        1.0,
        2.0,
        3.0,
        12.0,
        velocity_rows_per_tick=0.5,
        velocity_columns_per_tick=1.0,
    )

    assert advance_storm(storm, ticks=4) == StormState(
        "storm-a",
        3.0,
        6.0,
        3.0,
        12.0,
        velocity_rows_per_tick=0.5,
        velocity_columns_per_tick=1.0,
    )
    assert advance_storm(storm, ticks=0) == storm


def test_rainfall_field_has_radial_intensity_and_finite_support() -> None:
    world = build_demo_world()
    storm = StormState("storm-a", 4.0, 5.0, 2.0, 10.0)
    rainfall = rainfall_field(world, storm)

    assert rainfall.semantic == "rainfall"
    assert rainfall.unit == "mm"
    assert rainfall.sample((4, 5)) == pytest.approx(10.0)
    assert rainfall.sample((4, 6)) == pytest.approx(5.0)
    assert rainfall.sample((4, 7)) == pytest.approx(0.0)
    assert rainfall.sample((0, 0)) == pytest.approx(0.0)


def test_rainfall_respects_intensity_multiplier() -> None:
    world = build_demo_world()
    storm = StormState("storm-a", 4.0, 5.0, 2.0, 10.0, intensity_multiplier=0.4)

    assert rainfall_field(world, storm).sample((4, 5)) == pytest.approx(4.0)


def test_rainfall_preserves_geographic_no_data_cells() -> None:
    world = build_demo_world()
    elevation = world.elevation
    masked = RasterLayer(
        elevation.layer_id,
        elevation.semantic,
        elevation.unit,
        tuple(
            tuple(None if (r, c) == (4, 5) else value for c, value in enumerate(row))
            for r, row in enumerate(elevation.values)
        ),
    )

    masked_world = World(world.world_id, world.grid, masked, world.features)
    rainfall = rainfall_field(masked_world, StormState("storm-a", 4.0, 5.0, 2.0, 10.0))

    assert rainfall.sample((4, 5)) is None


@pytest.mark.parametrize(
    "kwargs",
    [
        {"radius_cells": 0.0},
        {"peak_rainfall_mm_per_tick": -1.0},
        {"intensity_multiplier": -0.1},
        {"velocity_rows_per_tick": float("nan")},
    ],
)
def test_invalid_storm_parameters_are_rejected(kwargs) -> None:
    values = {
        "storm_id": "storm-a",
        "centre_row": 1.0,
        "centre_column": 1.0,
        "radius_cells": 2.0,
        "peak_rainfall_mm_per_tick": 10.0,
    }
    values.update(kwargs)
    with pytest.raises(ValueError):
        StormState(**values)


@pytest.mark.parametrize("ticks", [-1, True, 1.5])
def test_invalid_storm_advance_ticks_are_rejected(ticks) -> None:
    storm = StormState("storm-a", 1.0, 1.0, 2.0, 10.0)
    with pytest.raises(ValueError):
        advance_storm(storm, ticks=ticks)


def test_ibtracs_translation_velocity_maps_to_grid_cells_per_tick() -> None:
    rows, columns = translation_velocity_cells_per_tick(
        17 * 0.5144444444444445,
        290.0,
        grid_cell_size_m=10_000.0,
        tick_duration_seconds=1_800.0,
    )

    assert rows == pytest.approx(0.5384081096)
    assert columns == pytest.approx(-1.4792641236)


@pytest.mark.parametrize(
    ("bearing", "expected_rows", "expected_columns"),
    [
        (0.0, 1.0, 0.0),
        (90.0, 0.0, 1.0),
        (180.0, -1.0, 0.0),
        (270.0, 0.0, -1.0),
    ],
)
def test_translation_velocity_cardinal_bearings(
    bearing: float, expected_rows: float, expected_columns: float
) -> None:
    rows, columns = translation_velocity_cells_per_tick(
        1.0,
        bearing,
        grid_cell_size_m=1.0,
        tick_duration_seconds=1.0,
    )

    assert rows == pytest.approx(expected_rows)
    assert columns == pytest.approx(expected_columns)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"translation_speed_m_s": -1.0},
        {"translation_bearing_degrees": 360.0},
        {"grid_cell_size_m": 0.0},
        {"tick_duration_seconds": 0.0},
        {"translation_speed_m_s": float("nan")},
    ],
)
def test_invalid_track_translation_velocity_inputs_are_rejected(kwargs) -> None:
    values = {
        "translation_speed_m_s": 10.0,
        "translation_bearing_degrees": 90.0,
        "grid_cell_size_m": 1_000.0,
        "tick_duration_seconds": 600.0,
    }
    values.update(kwargs)

    with pytest.raises(ValueError):
        translation_velocity_cells_per_tick(**values)
