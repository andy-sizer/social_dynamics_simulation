"""Tests for explicit geographic cyclone-track projection."""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from pyproj import Transformer

from social_dynamics_simulation.environment.storms.collection import (
    StormLifecycleTransition,
)
from social_dynamics_simulation.environment.storms.georeferencing import (
    project_track_to_grid,
)
from social_dynamics_simulation.environment.storms.ibtracs import read_ibtracs_tracks
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.environment.storms.track import (
    TropicalCycloneObservation,
    TropicalCycloneTrack,
)
from social_dynamics_simulation.geography.world import GridSpec


def _track_and_grid():
    inverse = Transformer.from_crs("EPSG:32652", "EPSG:4326", always_xy=True)
    x0, y0 = 500_000.0, 1_200_000.0
    lon0, lat0 = inverse.transform(x0, y0)
    lon1, lat1 = inverse.transform(x0 + 2_000.0, y0 + 1_000.0)
    start = datetime(2013, 11, 7, tzinfo=timezone.utc)
    track = TropicalCycloneTrack(
        storm_id="2013306N07162",
        source_dataset="IBTrACS",
        source_version="v04r01",
        observations=(
            TropicalCycloneObservation(
                start, lat0, lon0, "USA", source_record_id="haiyan-0"
            ),
            TropicalCycloneObservation(
                start + timedelta(hours=2),
                lat1,
                lon1,
                "USA",
                source_record_id="haiyan-1",
            ),
        ),
        storm_name="HAIYAN",
        basin="WP",
        source_series="USA",
        track_type="MAIN",
    )
    grid = GridSpec(
        rows=4,
        columns=5,
        cell_size_m=1_000.0,
        origin_x_m=x0 - 500.0,
        origin_y_m=y0 - 500.0,
        crs="EPSG:32652",
    )
    return track, grid, start


def test_geographic_track_projects_to_fractional_grid_fixes_and_velocity():
    track, grid, start = _track_and_grid()

    projected = project_track_to_grid(
        track,
        grid,
        model_crs="EPSG:32652",
        tick_times_utc=(start, start + timedelta(hours=2)),
        tick_indices=(3, 5),
    )

    assert projected.storm_id == track.storm_id
    assert projected.source_dataset == "IBTrACS"
    assert projected.source_series == "USA"
    assert projected.track_type == "MAIN"
    assert projected.source_crs == "EPSG:4326"
    assert projected.target_crs == "EPSG:32652"
    assert projected.fixes[0].tick == 3
    assert projected.fixes[0].centre_row == pytest.approx(0.0, abs=1e-6)
    assert projected.fixes[0].centre_column == pytest.approx(0.0, abs=1e-6)
    assert projected.fixes[1].centre_row == pytest.approx(1.0, abs=1e-6)
    assert projected.fixes[1].centre_column == pytest.approx(2.0, abs=1e-6)
    assert projected.fixes[0].velocity_rows_per_tick == pytest.approx(0.5)
    assert projected.fixes[0].velocity_columns_per_tick == pytest.approx(1.0)
    assert projected.fixes[1].velocity_rows_per_tick == pytest.approx(0.5)
    assert projected.fixes[1].velocity_columns_per_tick == pytest.approx(1.0)


def test_projection_normalizes_requested_times_to_utc():
    track, grid, start = _track_and_grid()
    offset = timezone(timedelta(hours=7))

    projected = project_track_to_grid(
        track,
        grid,
        model_crs="EPSG:32652",
        tick_times_utc=(
            start.astimezone(offset),
            (start + timedelta(hours=2)).astimezone(offset),
        ),
        tick_indices=(0, 2),
    )

    assert projected.tick_times_utc == (
        start,
        start + timedelta(hours=2),
    )


@pytest.mark.parametrize(
    ("tick_times", "tick_indices", "message"),
    [
        ((datetime(2013, 11, 7), datetime(2013, 11, 7, 2)), (0, 2), "timezone-aware"),
        (
            (
                datetime(2013, 11, 7, tzinfo=timezone.utc),
                datetime(2013, 11, 7, 2, tzinfo=timezone.utc),
            ),
            (2, 2),
            "strictly increasing",
        ),
        (
            (
                datetime(2013, 11, 7, tzinfo=timezone.utc),
                datetime(2013, 11, 7, 2, tzinfo=timezone.utc),
            ),
            (0, -1),
            "non-negative",
        ),
    ],
)
def test_invalid_tick_mappings_are_rejected(tick_times, tick_indices, message):
    track, grid, _ = _track_and_grid()
    with pytest.raises(ValueError, match=message):
        project_track_to_grid(
            track,
            grid,
            model_crs="EPSG:32652",
            tick_times_utc=tick_times,
            tick_indices=tick_indices,
        )


def test_geographic_projection_rejects_geographic_target_crs():
    track, grid, start = _track_and_grid()
    with pytest.raises(ValueError, match="projected CRS"):
        project_track_to_grid(
            track,
            grid,
            model_crs="EPSG:4326",
            tick_times_utc=(start, start + timedelta(hours=2)),
            tick_indices=(0, 2),
        )


def test_geographic_projection_rejects_grid_crs_mismatch():
    track, grid, start = _track_and_grid()
    mismatched = GridSpec(
        rows=grid.rows,
        columns=grid.columns,
        cell_size_m=grid.cell_size_m,
        origin_x_m=grid.origin_x_m,
        origin_y_m=grid.origin_y_m,
        crs="EPSG:32651",
    )
    with pytest.raises(ValueError, match="match the GridSpec CRS"):
        project_track_to_grid(
            track,
            mismatched,
            model_crs="EPSG:32652",
            tick_times_utc=(start, start + timedelta(hours=2)),
            tick_indices=(0, 2),
        )


def test_geographic_projection_rejects_track_outside_world_grid():
    track, grid, start = _track_and_grid()
    outside = GridSpec(
        rows=2,
        columns=2,
        cell_size_m=1_000.0,
        origin_x_m=grid.origin_x_m + 10_000.0,
        origin_y_m=grid.origin_y_m + 10_000.0,
        crs="EPSG:32652",
    )
    with pytest.raises(ValueError, match="outside the model grid"):
        project_track_to_grid(
            track,
            outside,
            model_crs="EPSG:32652",
            tick_times_utc=(start, start + timedelta(hours=2)),
            tick_indices=(0, 2),
        )


def test_geographic_projection_does_not_extrapolate_track_times():
    track, grid, start = _track_and_grid()
    with pytest.raises(ValueError, match="extrapolation is not allowed"):
        project_track_to_grid(
            track,
            grid,
            model_crs="EPSG:32652",
            tick_times_utc=(
                start - timedelta(hours=1),
                start + timedelta(hours=2),
            ),
            tick_indices=(0, 2),
        )


def test_curated_ibtracs_haiyan_excerpt_projects_to_model_grid():
    fixture = Path(__file__).parent / "fixtures" / "ibtracs_v04r01_haiyan_excerpt.csv"
    tracks = read_ibtracs_tracks(
        fixture,
        agency_series="USA",
        source_agency="jtwc_wp",
        track_type="main",
    )
    assert len(tracks) == 1
    track = tracks[0]
    assert len(track.observations) == 2

    transformer = Transformer.from_crs("EPSG:4326", "EPSG:32652", always_xy=True)
    projected = [
        transformer.transform(
            item.longitude_degrees,
            item.latitude_degrees,
        )
        for item in track.observations
    ]
    origin_x = min(point[0] for point in projected) - 5_000.0
    origin_y = min(point[1] for point in projected) - 5_000.0
    grid = GridSpec(
        rows=60,
        columns=60,
        cell_size_m=10_000.0,
        origin_x_m=origin_x,
        origin_y_m=origin_y,
        crs="EPSG:32652",
    )

    result = project_track_to_grid(
        track,
        grid,
        model_crs="EPSG:32652",
        tick_times_utc=tuple(item.observed_at for item in track.observations),
        tick_indices=(1, 13),
    )

    assert result.storm_id == "2013306N07162"
    assert result.source_agency == "jtwc_wp"
    assert result.source_series == "USA"
    assert result.track_type == "main"
    assert tuple(fix.tick for fix in result.fixes) == (1, 13)
    assert result.fixes[0].centre_row != pytest.approx(result.fixes[1].centre_row)
    assert result.fixes[0].centre_column != pytest.approx(result.fixes[1].centre_column)
    assert result.projection_software == "pyproj"
    assert result.projection_software_version
    assert "great-circle temporal interpolation" in result.transformation_method



def test_georeferenced_track_builds_storm_plan_from_explicit_lifecycle():
    track, grid, start = _track_and_grid()
    projected = project_track_to_grid(
        track,
        grid,
        model_crs="EPSG:32652",
        tick_times_utc=(start, start + timedelta(hours=2)),
        tick_indices=(1, 13),
    )
    initial_state = StormState(
        storm_id=track.storm_id,
        centre_row=projected.fixes[0].centre_row,
        centre_column=projected.fixes[0].centre_column,
        radius_cells=2.5,
        peak_rainfall_mm_per_tick=12.0,
    )
    lifecycle = (
        StormLifecycleTransition(0, "start"),
        StormLifecycleTransition(14, "end"),
    )

    plan = projected.to_storm_instance_plan(initial_state, lifecycle)

    assert plan.storm_id == track.storm_id
    assert plan.initial_state == initial_state
    assert plan.lifecycle == lifecycle
    assert plan.track_fixes == projected.fixes


def test_georeferenced_track_rejects_mismatched_initial_storm_identity():
    track, grid, start = _track_and_grid()
    projected = project_track_to_grid(
        track,
        grid,
        model_crs="EPSG:32652",
        tick_times_utc=(start, start + timedelta(hours=2)),
        tick_indices=(1, 13),
    )
    initial_state = StormState(
        storm_id="different-storm",
        centre_row=0.0,
        centre_column=0.0,
        radius_cells=2.5,
        peak_rainfall_mm_per_tick=12.0,
    )

    with pytest.raises(ValueError, match="storm ID must match"):
        projected.to_storm_instance_plan(
            initial_state,
            (
                StormLifecycleTransition(0, "start"),
                StormLifecycleTransition(14, "end"),
            ),
        )
