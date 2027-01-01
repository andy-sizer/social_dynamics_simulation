"""Tests for ERA5 environmental shear estimation and storm rainfall asymmetry."""

from datetime import datetime, timezone

import numpy as np
import pytest

from social_dynamics_simulation.environment.storms.model import (
    StormState,
    rainfall_field,
)
from social_dynamics_simulation.environment.storms.shear import (
    ERA5WindField,
    ShearRainfallConfig,
    VerticalWindShear,
    estimate_environmental_vertical_wind_shear,
    shear_asymmetric_rainfall_field,
    read_era5_pressure_level_wind_series,
    build_track_aligned_shear_rainfall_schedule,
)
from social_dynamics_simulation.geography.world import build_demo_world


def _wind_field(
    *,
    eastward_shear: float = 10.0,
    northward_shear: float = 0.0,
    latitudes: tuple[float, ...] = (-1.0, 0.0, 1.0),
    longitudes: tuple[float, ...] = (-1.0, 0.0, 1.0),
):
    shape = ((0.0, 0.0, 0.0),) * 3
    u200 = tuple((eastward_shear,) * 3 for _ in range(3))
    v200 = tuple((northward_shear,) * 3 for _ in range(3))
    return ERA5WindField(
        valid_time=datetime(2013, 11, 7, tzinfo=timezone.utc),
        latitudes_degrees=latitudes,
        longitudes_degrees=longitudes,
        u_200_m_s=u200,
        v_200_m_s=v200,
        u_850_m_s=shape,
        v_850_m_s=shape,
    )


def test_estimates_area_weighted_200_850_hpa_shear_vector():
    shear = estimate_environmental_vertical_wind_shear(
        _wind_field(),
        cyclone_latitude_degrees=0.0,
        cyclone_longitude_degrees=0.0,
        inner_radius_km=50.0,
        outer_radius_km=200.0,
    )

    assert shear.sample_count == 8
    assert shear.u_east_m_s == pytest.approx(10.0)
    assert shear.v_north_m_s == pytest.approx(0.0)
    assert shear.magnitude_m_s == pytest.approx(10.0)
    assert shear.bearing_degrees == pytest.approx(90.0)
    assert shear.downshear_left_bearing_degrees == pytest.approx(0.0)


def test_shear_estimator_excludes_cells_with_any_missing_wind_component():
    field = _wind_field()
    u200 = tuple(
        tuple(
            None if (row, column) == (0, 0) else value
            for column, value in enumerate(values)
        )
        for row, values in enumerate(field.u_200_m_s)
    )
    field = ERA5WindField(
        valid_time=field.valid_time,
        latitudes_degrees=field.latitudes_degrees,
        longitudes_degrees=field.longitudes_degrees,
        u_200_m_s=u200,
        v_200_m_s=field.v_200_m_s,
        u_850_m_s=field.u_850_m_s,
        v_850_m_s=field.v_850_m_s,
    )

    shear = estimate_environmental_vertical_wind_shear(
        field,
        cyclone_latitude_degrees=0.0,
        cyclone_longitude_degrees=0.0,
        inner_radius_km=50.0,
        outer_radius_km=200.0,
    )

    assert shear.sample_count == 7
    assert shear.u_east_m_s == pytest.approx(10.0)


def test_shear_estimator_rejects_empty_annulus():
    with pytest.raises(ValueError, match="no complete ERA5 wind cells"):
        estimate_environmental_vertical_wind_shear(
            _wind_field(),
            cyclone_latitude_degrees=0.0,
            cyclone_longitude_degrees=0.0,
            inner_radius_km=500.0,
            outer_radius_km=600.0,
        )


def test_shear_asymmetry_has_downshear_left_maximum_in_northern_hemisphere():
    world = build_demo_world()
    storm = StormState("shear-test", 4.0, 4.0, 3.0, 10.0)
    shear = VerticalWindShear(
        u_east_m_s=10.0,
        v_north_m_s=0.0,
        sample_count=8,
        inner_radius_km=500.0,
        outer_radius_km=750.0,
    )

    rainfall = shear_asymmetric_rainfall_field(world, storm, shear)

    assert rainfall.sample((5, 4)) > rainfall.sample((3, 4))
    assert rainfall.sample((4, 5)) == pytest.approx(rainfall.sample((4, 3)))


def test_zero_shear_asymmetry_strength_recovers_symmetric_baseline():
    world = build_demo_world()
    storm = StormState("shear-test", 4.0, 4.0, 3.0, 10.0)
    shear = VerticalWindShear(
        u_east_m_s=10.0,
        v_north_m_s=0.0,
        sample_count=8,
        inner_radius_km=500.0,
        outer_radius_km=750.0,
    )

    symmetric = rainfall_field(world, storm)
    disabled = shear_asymmetric_rainfall_field(
        world, storm, shear, ShearRainfallConfig(strength=0.0)
    )

    assert disabled.values == symmetric.values


@pytest.mark.parametrize("strength", [-0.1, 1.1, float("nan")])
def test_invalid_shear_asymmetry_strength_is_rejected(strength):
    with pytest.raises(ValueError, match="strength"):
        ShearRainfallConfig(strength=strength)


@pytest.mark.parametrize("reference_shear", [0.0, -1.0, float("nan")])
def test_invalid_reference_shear_is_rejected(reference_shear):
    with pytest.raises(ValueError, match="reference_shear_m_s"):
        ShearRainfallConfig(reference_shear_m_s=reference_shear)


@pytest.mark.parametrize(
    ("shear_speed", "expected_factor"),
    [(0.0, 1.0), (3.75, 1.175), (7.5, 1.35), (15.0, 1.35)],
)
def test_asymmetry_strength_scales_with_shear_magnitude(shear_speed, expected_factor):
    world = build_demo_world()
    storm = StormState("shear-scaling", 4.0, 4.0, 3.0, 10.0)
    shear = VerticalWindShear(
        u_east_m_s=shear_speed,
        v_north_m_s=0.0,
        sample_count=8,
        inner_radius_km=200.0,
        outer_radius_km=800.0,
    )

    rainfall = shear_asymmetric_rainfall_field(world, storm, shear)

    assert rainfall.sample((5, 4)) == pytest.approx(
        rainfall_field(world, storm).sample((5, 4)) * expected_factor
    )


def test_shear_asymmetry_preserves_geographic_no_data():
    world = build_demo_world()
    storm = StormState("shear-test", 4.0, 4.0, 3.0, 10.0)
    shear = VerticalWindShear(
        u_east_m_s=10.0,
        v_north_m_s=0.0,
        sample_count=8,
        inner_radius_km=500.0,
        outer_radius_km=750.0,
    )
    from social_dynamics_simulation.geography.world import RasterLayer, World

    elevation = world.elevation
    masked = RasterLayer(
        elevation.layer_id,
        elevation.semantic,
        elevation.unit,
        tuple(
            tuple(
                None if (row, column) == (4, 4) else value
                for column, value in enumerate(values)
            )
            for row, values in enumerate(elevation.values)
        ),
    )
    masked_world = World(world.world_id, world.grid, masked, world.features)

    rainfall = shear_asymmetric_rainfall_field(masked_world, storm, shear)

    assert rainfall.sample((4, 4)) is None


def test_zero_magnitude_shear_does_not_create_an_arbitrary_directional_bias():
    world = build_demo_world()
    storm = StormState("calm-shear", 4.0, 4.0, 3.0, 10.0)
    shear = VerticalWindShear(
        u_east_m_s=0.0,
        v_north_m_s=0.0,
        sample_count=8,
        inner_radius_km=500.0,
        outer_radius_km=750.0,
    )

    asymmetric = shear_asymmetric_rainfall_field(world, storm, shear)
    symmetric = rainfall_field(world, storm)

    assert asymmetric.values == symmetric.values


def test_default_shear_annulus_is_200_to_800_km():
    field = _wind_field(
        latitudes=(-2.0, 0.0, 2.0),
        longitudes=(-2.0, 0.0, 2.0),
    )

    shear = estimate_environmental_vertical_wind_shear(
        field,
        cyclone_latitude_degrees=0.0,
        cyclone_longitude_degrees=0.0,
    )

    assert shear.inner_radius_km == 200.0
    assert shear.outer_radius_km == 800.0
    assert shear.sample_count == 8


@pytest.mark.parametrize(
    ("u_east", "v_north", "bearing", "downshear_left"),
    [
        (0.0, 10.0, 0.0, 270.0),
        (10.0, 0.0, 90.0, 0.0),
        (0.0, -10.0, 180.0, 90.0),
        (-10.0, 0.0, 270.0, 180.0),
    ],
)
def test_shear_bearing_uses_clockwise_from_north_convention(
    u_east, v_north, bearing, downshear_left
):
    shear = VerticalWindShear(
        u_east_m_s=u_east,
        v_north_m_s=v_north,
        sample_count=8,
        inner_radius_km=200.0,
        outer_radius_km=800.0,
    )

    assert shear.bearing_degrees == pytest.approx(bearing)
    assert shear.downshear_left_bearing_degrees == pytest.approx(downshear_left)


def test_southern_hemisphere_inner_core_peak_mirrors_northern_hemisphere():
    world = build_demo_world()
    storm = StormState("southern-shear", 4.0, 5.0, 3.0, 10.0)
    shear = VerticalWindShear(10.0, 0.0, 8, 200.0, 800.0)

    north = shear_asymmetric_rainfall_field(
        world, storm, shear, ShearRainfallConfig(hemisphere="north")
    )
    south = shear_asymmetric_rainfall_field(
        world, storm, shear, ShearRainfallConfig(hemisphere="south")
    )

    assert north.sample((5, 5)) > north.sample((3, 5))
    assert south.sample((3, 5)) > south.sample((5, 5))


def test_inner_core_and_outer_rainband_use_opposite_shear_modes():
    world = build_demo_world()
    storm = StormState("two-mode-shear", 4.0, 5.0, 3.0, 10.0)
    shear = VerticalWindShear(10.0, 0.0, 8, 200.0, 800.0)

    rainfall = shear_asymmetric_rainfall_field(world, storm, shear)

    # At one cell from the centre, the NH inner-core maximum is downshear-left.
    assert rainfall.sample((5, 5)) > rainfall.sample((3, 5))
    # Near the outer edge, the outer-rainband mode is on the opposite side.
    assert rainfall.sample((2, 5)) > rainfall.sample((6, 5))


def test_storm_motion_is_a_separate_optional_secondary_asymmetry():
    world = build_demo_world()
    storm = StormState("motion-asymmetry", 4.0, 5.0, 3.0, 10.0)
    zero_shear = VerticalWindShear(0.0, 0.0, 8, 200.0, 800.0)
    config = ShearRainfallConfig(
        strength=0.0,
        outer_rainband_strength=0.0,
        motion_strength=0.3,
    )

    with pytest.raises(ValueError, match="storm motion bearing and speed are required"):
        shear_asymmetric_rainfall_field(world, storm, zero_shear, config)

    rainfall = shear_asymmetric_rainfall_field(
        world,
        storm,
        zero_shear,
        config,
        storm_motion_bearing_degrees=90.0,
        storm_motion_speed_m_s=10.0,
    )

    # NH right-of-motion is the secondary maximum for eastward translation.
    assert rainfall.sample((3, 5)) > rainfall.sample((5, 5))
    assert all(
        value is None or value >= 0.0 for row in rainfall.values for value in row
    )


def test_storm_motion_strength_is_capped_by_reference_translation_speed():
    world = build_demo_world()
    storm = StormState("motion-cap", 4.0, 5.0, 3.0, 10.0)
    zero_shear = VerticalWindShear(0.0, 0.0, 8, 200.0, 800.0)
    config = ShearRainfallConfig(
        strength=0.0,
        outer_rainband_strength=0.0,
        motion_strength=0.3,
        reference_motion_m_s=10.0,
    )

    capped = shear_asymmetric_rainfall_field(
        world,
        storm,
        zero_shear,
        config,
        storm_motion_bearing_degrees=90.0,
        storm_motion_speed_m_s=20.0,
    )
    reference = shear_asymmetric_rainfall_field(
        world,
        storm,
        zero_shear,
        config,
        storm_motion_bearing_degrees=90.0,
        storm_motion_speed_m_s=10.0,
    )

    assert capped.values == reference.values


def test_combined_shear_and_motion_amplitudes_cannot_exceed_one():
    with pytest.raises(ValueError, match="combined shear and motion strengths"):
        ShearRainfallConfig(strength=0.8, motion_strength=0.3)


def test_era5_pressure_level_series_reads_exact_times_and_normalises_grid_order(
    tmp_path,
):
    netCDF4 = pytest.importorskip("netCDF4")
    pytest.importorskip("xarray")
    from datetime import timedelta

    path = tmp_path / "pressure-level-winds.nc"
    with netCDF4.Dataset(path, "w") as dataset:
        dataset.createDimension("valid_time", 2)
        dataset.createDimension("pressure_level", 2)
        dataset.createDimension("latitude", 2)
        dataset.createDimension("longitude", 3)
        times = dataset.createVariable("valid_time", "i8", ("valid_time",))
        times.units = "hours since 2013-11-07 00:00:00"
        times.calendar = "standard"
        times[:] = [0, 1]
        levels = dataset.createVariable("pressure_level", "i4", ("pressure_level",))
        levels[:] = [200, 850]
        latitude = dataset.createVariable("latitude", "f4", ("latitude",))
        latitude[:] = [10.0, 11.0]
        longitude = dataset.createVariable("longitude", "f4", ("longitude",))
        longitude[:] = [120.0, 121.0, 122.0]
        # Deliberately store longitude before latitude to test dimension handling.
        shape = (2, 2, 3, 2)
        for name, base in (("u", 10.0), ("v", 20.0)):
            variable = dataset.createVariable(
                name,
                "f4",
                ("valid_time", "pressure_level", "longitude", "latitude"),
            )
            variable[:] = (
                np.arange(np.prod(shape), dtype=np.float32).reshape(shape) + base
            )

    first_time = datetime(2013, 11, 7, tzinfo=timezone.utc)
    series = read_era5_pressure_level_wind_series(
        path,
        valid_times=(first_time, first_time + timedelta(hours=1)),
    )

    assert len(series) == 2
    assert series[0].valid_time == first_time
    assert series[1].valid_time == first_time + timedelta(hours=1)
    assert len(series[0].u_200_m_s) == 2
    assert len(series[0].u_200_m_s[0]) == 3
    assert series[0].u_200_m_s[0][0] == pytest.approx(10.0)
    assert series[1].u_200_m_s[0][0] == pytest.approx(22.0)


def test_era5_pressure_level_series_rejects_unsorted_or_duplicate_times(tmp_path):
    first_time = datetime(2013, 11, 7, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="strictly increasing"):
        read_era5_pressure_level_wind_series(
            tmp_path / "not-opened.nc",
            valid_times=(first_time, first_time),
        )


def test_era5_pressure_level_series_requires_timezone_aware_times(tmp_path):
    with pytest.raises(ValueError, match="timezone-aware"):
        read_era5_pressure_level_wind_series(
            tmp_path / "not-opened.nc",
            valid_times=(datetime(2013, 11, 7),),
        )


def test_track_aligned_shear_schedule_uses_hourly_track_positions_and_motion():
    from social_dynamics_simulation.environment.storms.track import (
        TropicalCycloneObservation,
        TropicalCycloneTrack,
    )
    from social_dynamics_simulation.geography.world import GridSpec, RasterLayer, World
    from datetime import timedelta

    start = datetime(2013, 11, 7, tzinfo=timezone.utc)
    track = TropicalCycloneTrack(
        storm_id="2013306N07162",
        source_dataset="synthetic IBTrACS",
        source_version="test",
        source_series="USA",
        track_type="MAIN",
        observations=(
            TropicalCycloneObservation(
                start, 0.0, 0.0, "JTWC_WP", coordinate_source="test"
            ),
            TropicalCycloneObservation(
                start + timedelta(hours=3),
                0.0,
                0.3,
                "JTWC_WP",
                coordinate_source="test",
            ),
        ),
    )
    coordinates = tuple(float(value) for value in range(-4, 5))
    rows = tuple((0.0,) * 9 for _ in range(9))
    winds = ERA5WindField(
        valid_time=start + timedelta(hours=1),
        latitudes_degrees=coordinates,
        longitudes_degrees=coordinates,
        u_200_m_s=tuple((10.0,) * 9 for _ in range(9)),
        v_200_m_s=rows,
        u_850_m_s=rows,
        v_850_m_s=rows,
    )
    winds_later = ERA5WindField(
        valid_time=start + timedelta(hours=2),
        latitudes_degrees=coordinates,
        longitudes_degrees=coordinates,
        u_200_m_s=tuple((10.0,) * 9 for _ in range(9)),
        v_200_m_s=rows,
        u_850_m_s=rows,
        v_850_m_s=rows,
    )
    grid = GridSpec(10, 10, 100_000.0, -500_000.0, -500_000.0, "EPSG:3857")
    elevation = RasterLayer(
        "elevation", "elevation", "m", tuple((0.0,) * 10 for _ in range(10))
    )
    world = World("large-synthetic-world", grid, elevation, ())
    storm = StormState("haiyan", 4.5, 4.5, 3.0, 10.0)
    config = ShearRainfallConfig(motion_strength=0.2)

    schedule = build_track_aligned_shear_rainfall_schedule(
        world,
        storm,
        (winds, winds_later),
        track,
        model_crs="EPSG:3857",
        config=config,
    )

    assert len(schedule) == 2
    assert all(layer.semantic == "rainfall" for layer in schedule)
    assert schedule[0].shape == (10, 10)
    assert schedule[0].values != schedule[1].values
