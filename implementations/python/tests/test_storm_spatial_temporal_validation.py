"""Spatial and temporal validation matrix for deterministic storm forcing.

These cases test geometric and numerical invariants of the simplified radial
forcing model. They are not meteorological reference cases or forecast
validation.
"""

import pytest

from social_dynamics_simulation.environment.storms.model import (
    StormState,
    advance_storm,
    rainfall_field,
)
from social_dynamics_simulation.geography.world import build_demo_world


@pytest.mark.parametrize(
    ("row_velocity", "column_velocity", "ticks", "expected_row", "expected_column"),
    [
        (0.0, 1.0, 4, 4.0, 9.0),
        (1.0, 0.0, 3, 7.0, 5.0),
        (0.5, -0.5, 4, 6.0, 3.0),
        (-0.75, 0.25, 4, 1.0, 6.0),
    ],
)
def test_storm_track_positions_are_deterministic_for_directional_tracks(
    row_velocity, column_velocity, ticks, expected_row, expected_column
):
    storm = StormState(
        "track-case",
        4.0,
        5.0,
        2.5,
        12.0,
        velocity_rows_per_tick=row_velocity,
        velocity_columns_per_tick=column_velocity,
    )

    moved = advance_storm(storm, ticks=ticks)

    assert moved.centre_row == pytest.approx(expected_row)
    assert moved.centre_column == pytest.approx(expected_column)
    assert moved.radius_cells == storm.radius_cells
    assert moved.peak_rainfall_mm_per_tick == storm.peak_rainfall_mm_per_tick


@pytest.mark.parametrize(
    ("radius_cells", "sample_column", "expected_rainfall"),
    [
        (2.0, 5, 12.0),
        (2.0, 6, 6.0),
        (2.0, 7, 0.0),
        (4.0, 6, 9.0),
        (4.0, 7, 6.0),
    ],
)
def test_radial_rainfall_reference_points(
    radius_cells, sample_column, expected_rainfall
):
    world = build_demo_world()
    storm = StormState("radial-case", 4.0, 5.0, radius_cells, 12.0)

    rainfall = rainfall_field(world, storm)

    assert rainfall.sample((4, sample_column)) == pytest.approx(expected_rainfall)


def test_intensity_multiplier_scales_the_complete_rainfall_field():
    world = build_demo_world()
    baseline = StormState("intensity-case", 4.0, 5.0, 3.0, 10.0)
    intensified = StormState(
        "intensity-case", 4.0, 5.0, 3.0, 10.0, intensity_multiplier=1.7
    )

    baseline_field = rainfall_field(world, baseline)
    intensified_field = rainfall_field(world, intensified)

    for baseline_row, intensified_row in zip(
        baseline_field.values, intensified_field.values, strict=True
    ):
        for baseline_value, intensified_value in zip(
            baseline_row, intensified_row, strict=True
        ):
            if baseline_value is None:
                assert intensified_value is None
            else:
                assert intensified_value == pytest.approx(baseline_value * 1.7)


def test_moving_storm_peak_tracks_the_updated_centre_each_tick():
    world = build_demo_world()
    storm = StormState(
        "moving-case",
        4.0,
        3.0,
        2.0,
        15.0,
        velocity_columns_per_tick=1.0,
    )

    first = rainfall_field(world, storm)
    second_storm = advance_storm(storm)
    second = rainfall_field(world, second_storm)
    third_storm = advance_storm(second_storm)
    third = rainfall_field(world, third_storm)

    assert first.sample((4, 3)) == pytest.approx(15.0)
    assert second.sample((4, 4)) == pytest.approx(15.0)
    assert third.sample((4, 5)) == pytest.approx(15.0)
    assert second.sample((4, 3)) == pytest.approx(7.5)
    assert third.sample((4, 3)) == pytest.approx(0.0)


def test_track_translation_preserves_local_rainfall_profile():
    world = build_demo_world()
    first_storm = StormState("translation-case", 4.0, 4.0, 3.0, 9.0)
    shifted_storm = StormState("translation-case", 5.0, 5.0, 3.0, 9.0)

    first = rainfall_field(world, first_storm)
    shifted = rainfall_field(world, shifted_storm)

    for row in range(1, world.grid.rows - 1):
        for column in range(1, world.grid.columns - 1):
            first_value = first.sample((row, column))
            shifted_value = shifted.sample((row + 1, column + 1))
            if first_value is None:
                assert shifted_value is None
            else:
                assert shifted_value == pytest.approx(first_value)


def test_zero_intensity_is_a_zero_forcing_field_without_changing_footprint():
    world = build_demo_world()
    storm = StormState(
        "inactive-intensity-case",
        4.0,
        5.0,
        3.0,
        12.0,
        intensity_multiplier=0.0,
    )

    rainfall = rainfall_field(world, storm)

    assert all(
        value is None or value == pytest.approx(0.0)
        for row in rainfall.values
        for value in row
    )


def test_rainfall_field_is_finite_and_non_negative_for_valid_storm():
    import math

    world = build_demo_world()
    storm = StormState(
        "finite-field-case",
        4.0,
        5.0,
        3.5,
        18.0,
        velocity_rows_per_tick=0.25,
        velocity_columns_per_tick=-0.5,
        intensity_multiplier=1.4,
    )

    rainfall = rainfall_field(world, storm)

    assert all(
        value is None or (math.isfinite(value) and value >= 0.0)
        for row in rainfall.values
        for value in row
    )
