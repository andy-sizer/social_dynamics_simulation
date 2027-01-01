"""Tests for NOAA IBTrACS CSV ingestion and provenance."""

from datetime import datetime, timezone
from io import StringIO

import pytest

from social_dynamics_simulation.environment.storms.ibtracs import read_ibtracs_tracks
from social_dynamics_simulation.environment.storms.track import (\n    interpolate_track_observation,\n)

HEADER = (
    "SID,NAME,BASIN,ISO_TIME,TRACK_TYPE,LAT,LON,WMO_WIND,WMO_PRES,"
    "WMO_AGENCY,USA_AGENCY,USA_LAT,USA_LON,USA_WIND,USA_PRES,USA_RMW,"
    "STORM_SPEED,STORM_DIR"
)
UNITS = (
    ",,,(YYYY-MM-DD HH:mm:ss),,degrees_north,degrees_east,knots,mb,,,"
    "degrees_north,degrees_east,knots,mb,nautical_miles,knots,degrees"
)


def csv_text(rows: list[str]) -> StringIO:
    return StringIO("\n".join([HEADER, UNITS, *rows]))


def row(
    timestamp: str,
    *,
    current_track_type: str = "MAIN",
    wmo_agency: str = "tokyo",
    usa_agency: str = "JTWC_WP",
    lat: str = "11.5",
    lon: str = "125.0",
    usa_lat: str = "11.6",
    usa_lon: str = "125.1",
    wmo_wind: str = "100",
    usa_wind: str = "120",
    wmo_pressure: str = "900",
    usa_pressure: str = "890",
    rmw: str = "20",
    storm_speed: str = "17",
    storm_direction: str = "290",
) -> str:
    return (
        f"2013306N07162,Haiyan,WP,{timestamp},{current_track_type},"
        f"{lat},{lon},{wmo_wind},{wmo_pressure},{wmo_agency},"
        f"{usa_agency},{usa_lat},{usa_lon},{usa_wind},{usa_pressure},{rmw},"
        f"{storm_speed},{storm_direction}"
    )


def test_reads_usa_series_with_agency_coordinates_and_si_conversions() -> None:
    tracks = read_ibtracs_tracks(
        csv_text(
            [row("2013-11-07 00:00:00"), row("2013-11-07 06:00:00", usa_wind="100")]
        ),
        agency_series="USA",
    )
    assert len(tracks) == 1
    track = tracks[0]
    assert track.storm_id == "2013306N07162"
    assert track.storm_name == "Haiyan"
    assert track.basin == "WP"
    assert track.source_series == "USA"
    assert track.track_type == "MAIN"
    observation = track.observations[0]
    assert observation.source_agency == "JTWC_WP"
    assert observation.latitude_degrees == 11.6
    assert observation.longitude_degrees == 125.1
    assert observation.coordinate_source == "IBTrACS USA_LAT/USA_LON"
    assert observation.maximum_sustained_wind_m_s == pytest.approx(
        120 * 0.5144444444444445
    )
    assert observation.wind_averaging_period_seconds == 60
    assert observation.central_pressure_pa == 89000
    assert observation.radius_maximum_winds_m == 37040
    assert observation.translation_speed_m_s == pytest.approx(17 * 0.5144444444444445)
    assert observation.translation_bearing_degrees == 290


def test_reads_wmo_series_and_preserves_agency_averaging_convention() -> None:
    tracks = read_ibtracs_tracks(
        csv_text([row("2013-11-07 00:00:00", wmo_agency="tokyo")]),
        agency_series="WMO",
    )
    observation = tracks[0].observations[0]
    assert tracks[0].source_series == "WMO"
    assert observation.source_agency == "tokyo"
    assert observation.latitude_degrees == 11.5
    assert observation.longitude_degrees == 125.0
    assert observation.coordinate_source == "IBTrACS merged LAT/LON"
    assert observation.maximum_sustained_wind_m_s == pytest.approx(
        100 * 0.5144444444444445
    )
    assert observation.wind_averaging_period_seconds == 600
    assert observation.central_pressure_pa == 90000
    assert observation.translation_speed_m_s == pytest.approx(17 * 0.5144444444444445)
    assert observation.translation_bearing_degrees == 290


def test_partitions_track_when_reporting_agency_changes() -> None:
    tracks = read_ibtracs_tracks(
        csv_text(
            [
                row("2013-11-07 00:00:00", usa_agency="JTWC_WP"),
                row("2013-11-07 06:00:00", usa_agency="ATCF"),
            ]
        ),
        agency_series="USA",
    )
    assert len(tracks) == 2
    assert {track.observations[0].source_agency for track in tracks} == {
        "JTWC_WP",
        "ATCF",
    }
    assert all(track.storm_id == "2013306N07162" for track in tracks)


def test_partitions_best_and_provisional_track_types() -> None:
    tracks = read_ibtracs_tracks(
        csv_text(
            [
                row("2013-11-07 00:00:00", current_track_type="MAIN"),
                row("2013-11-07 06:00:00", current_track_type="US-PROVISIONAL"),
            ]
        ),
        agency_series="USA",
    )
    assert len(tracks) == 2
    assert {track.track_type for track in tracks} == {"MAIN", "US-PROVISIONAL"}


def test_can_filter_to_one_exact_reporting_agency() -> None:
    tracks = read_ibtracs_tracks(
        csv_text(
            [
                row("2013-11-07 00:00:00", usa_agency="JTWC_WP"),
                row("2013-11-07 06:00:00", usa_agency="ATCF"),
            ]
        ),
        agency_series="USA",
        source_agency="ATCF",
    )
    assert len(tracks) == 1
    assert tracks[0].observations[0].source_agency == "ATCF"


def test_can_filter_to_one_track_type() -> None:
    tracks = read_ibtracs_tracks(
        csv_text(
            [
                row("2013-11-07 00:00:00", current_track_type="MAIN"),
                row("2013-11-07 06:00:00", current_track_type="PROVISIONAL"),
            ]
        ),
        agency_series="USA",
        track_type="MAIN",
    )
    assert len(tracks) == 1
    assert tracks[0].track_type == "MAIN"
    assert len(tracks[0].observations) == 1


def test_missing_measurements_remain_none() -> None:
    tracks = read_ibtracs_tracks(
        csv_text(
            [
                row(
                    "2013-11-07 00:00:00",
                    usa_wind="-9999",
                    usa_pressure="-9999",
                    rmw="-9999",
                    storm_speed="-9999",
                    storm_direction="-9999",
                )
            ]
        ),
        agency_series="USA",
    )
    observation = tracks[0].observations[0]
    assert observation.maximum_sustained_wind_m_s is None
    assert observation.wind_averaging_period_seconds is None
    assert observation.central_pressure_pa is None
    assert observation.radius_maximum_winds_m is None
    assert observation.translation_speed_m_s is None
    assert observation.translation_bearing_degrees is None


def test_rows_without_selected_series_coordinates_are_skipped() -> None:
    tracks = read_ibtracs_tracks(
        csv_text(
            [row("2013-11-07 00:00:00", usa_lat="-9999"), row("2013-11-07 06:00:00")]
        ),
        agency_series="USA",
    )
    assert len(tracks) == 1
    assert len(tracks[0].observations) == 1
    assert (
        tracks[0].observations[0].observed_at.isoformat() == "2013-11-07T06:00:00+00:00"
    )


@pytest.mark.parametrize("agency_series", ["usa", "WMO ", "other", ""])
def test_rejects_unsupported_agency_series(agency_series: str) -> None:
    with pytest.raises(ValueError, match="agency_series"):
        read_ibtracs_tracks(csv_text([]), agency_series=agency_series)


def test_rejects_missing_required_columns() -> None:
    with pytest.raises(ValueError, match="missing required columns"):
        read_ibtracs_tracks(StringIO("SID,ISO_TIME\n,,"), agency_series="USA")


def test_rejects_missing_track_type() -> None:
    malformed = csv_text([row("2013-11-07 00:00:00")])
    lines = malformed.getvalue().splitlines()
    lines[2] = lines[2].replace(",MAIN,", ",,", 1)
    with pytest.raises(ValueError, match="TRACK_TYPE"):
        read_ibtracs_tracks(StringIO("\n".join(lines)), agency_series="USA")


def test_rejects_duplicate_timestamp_within_same_agency_track() -> None:
    with pytest.raises(ValueError, match="strictly time-ordered"):
        read_ibtracs_tracks(
            csv_text([row("2013-11-07 00:00:00"), row("2013-11-07 00:00:00")]),
            agency_series="USA",
        )


def test_rejects_invalid_coordinates_and_numeric_values() -> None:
    with pytest.raises(ValueError, match="latitude_degrees"):
        read_ibtracs_tracks(
            csv_text([row("2013-11-07 00:00:00", usa_lat="91")]),
            agency_series="USA",
        )


def test_rejects_invalid_timestamp() -> None:
    with pytest.raises(ValueError, match="ISO_TIME"):
        read_ibtracs_tracks(csv_text([row("not-a-date")]), agency_series="USA")


def test_unknown_wmo_averaging_period_is_not_invented() -> None:
    tracks = read_ibtracs_tracks(
        csv_text([row("2013-11-07 00:00:00", wmo_agency="unlisted_agency")]),
        agency_series="WMO",
    )
    assert tracks[0].observations[0].wind_averaging_period_seconds is None


def test_ingests_real_haiyan_jtwc_observation_excerpt() -> None:
    from pathlib import Path

    fixture = Path(__file__).parent / "fixtures" / "ibtracs_v04r01_haiyan_excerpt.csv"
    tracks = read_ibtracs_tracks(
        fixture,
        agency_series="USA",
        source_agency="jtwc_wp",
        track_type="main",
    )

    assert len(tracks) == 1
    track = tracks[0]
    assert track.storm_id == "2013306N07162"
    assert track.storm_name == "HAIYAN"
    assert track.source_version == "v04r01"
    assert track.source_series == "USA"
    assert track.track_type == "main"
    assert [item.observed_at.isoformat() for item in track.observations] == [
        "2013-11-07T00:00:00+00:00",
        "2013-11-07T12:00:00+00:00",
    ]
    first, peak = track.observations
    assert first.source_agency == "jtwc_wp"
    assert first.latitude_degrees == pytest.approx(8.70)
    assert first.longitude_degrees == pytest.approx(132.70)
    assert first.maximum_sustained_wind_m_s == pytest.approx(155 * 0.5144444444444445)
    assert first.central_pressure_pa == pytest.approx(90700.0)
    assert first.radius_maximum_winds_m == pytest.approx(15 * 1852.0)
    assert first.translation_speed_m_s == pytest.approx(17 * 0.5144444444444445)
    assert first.translation_bearing_degrees == pytest.approx(290.0)
    assert peak.maximum_sustained_wind_m_s == pytest.approx(170 * 0.5144444444444445)
    assert peak.central_pressure_pa == pytest.approx(89500.0)
    assert peak.radius_maximum_winds_m == pytest.approx(17 * 1852.0)
    assert peak.translation_speed_m_s == pytest.approx(22 * 0.5144444444444445)
    assert peak.translation_bearing_degrees == pytest.approx(290.0)


def test_ingests_real_haiyan_wmo_observation_excerpt() -> None:
    from pathlib import Path

    fixture = Path(__file__).parent / "fixtures" / "ibtracs_v04r01_haiyan_excerpt.csv"
    tracks = read_ibtracs_tracks(
        fixture,
        agency_series="WMO",
        source_agency="tokyo",
        track_type="main",
    )

    assert len(tracks) == 1
    track = tracks[0]
    assert track.storm_id == "2013306N07162"
    assert track.source_series == "WMO"
    assert track.track_type == "main"
    first, peak = track.observations
    assert first.source_agency == "tokyo"
    assert first.latitude_degrees == pytest.approx(8.70)
    assert first.longitude_degrees == pytest.approx(132.80)
    assert first.maximum_sustained_wind_m_s == pytest.approx(115 * 0.5144444444444445)
    assert first.wind_averaging_period_seconds == 600
    assert first.central_pressure_pa == pytest.approx(90500.0)
    assert peak.maximum_sustained_wind_m_s == pytest.approx(125 * 0.5144444444444445)
    assert peak.wind_averaging_period_seconds == 600
    assert peak.central_pressure_pa == pytest.approx(89500.0)


@pytest.mark.parametrize("storm_speed", ["-1"])
def test_rejects_negative_translation_speed(storm_speed: str) -> None:
    with pytest.raises(ValueError, match="negative STORM_SPEED"):
        read_ibtracs_tracks(
            csv_text([row("2013-11-07 00:00:00", storm_speed=storm_speed)]),
            agency_series="USA",
        )


@pytest.mark.parametrize("storm_direction", ["-1", "361"])
def test_rejects_invalid_translation_bearing(storm_direction: str) -> None:
    with pytest.raises(ValueError, match="invalid STORM_DIR"):
        read_ibtracs_tracks(
            csv_text([row("2013-11-07 00:00:00", storm_direction=storm_direction)]),
            agency_series="USA",
        )


def test_normalizes_360_degree_translation_bearing_to_north() -> None:
    tracks = read_ibtracs_tracks(
        csv_text([row("2013-11-07 00:00:00", storm_direction="360")]),
        agency_series="USA",
    )
    assert tracks[0].observations[0].translation_bearing_degrees == 0.0



def test_interpolates_track_position_and_motion_between_agency_fixes() -> None:
    track = read_ibtracs_tracks(
        csv_text(
            [
                row("2013-11-07 00:00:00", usa_lat="10.0", usa_lon="120.0"),
                row(
                    "2013-11-07 06:00:00",
                    usa_lat="12.0",
                    usa_lon="122.0",
                    usa_wind="100",
                    usa_pressure="910",
                ),
            ]
        ),
        agency_series="USA",
        source_agency="JTWC_WP",
    )[0]

    midpoint = interpolate_track_observation(
        track, datetime(2013, 11, 7, 3, tzinfo=timezone.utc)
    )

    assert midpoint.coordinate_source == "great_circle_interpolation"
    assert midpoint.latitude_degrees == pytest.approx(11.0, abs=0.01)
    assert midpoint.longitude_degrees == pytest.approx(121.0, abs=0.01)
    assert midpoint.translation_speed_m_s > 0
    assert 0.0 <= midpoint.translation_bearing_degrees < 360.0
    assert midpoint.maximum_sustained_wind_m_s == pytest.approx(
        (120 + 100) * 0.5144444444444445 / 2
    )


def test_track_interpolation_returns_exact_observation_without_rewriting_it() -> None:
    track = read_ibtracs_tracks(
        csv_text([row("2013-11-07 00:00:00"), row("2013-11-07 06:00:00")]),
        agency_series="USA",
    )[0]
    observation = track.observations[0]

    assert (
        interpolate_track_observation(track, observation.observed_at)
        is observation
    )


def test_track_interpolation_rejects_extrapolation() -> None:
    track = read_ibtracs_tracks(
        csv_text([row("2013-11-07 00:00:00"), row("2013-11-07 06:00:00")]),
        agency_series="USA",
    )[0]

    with pytest.raises(ValueError, match="extrapolation is not allowed"):
        interpolate_track_observation(
            track, datetime(2013, 11, 6, 23, tzinfo=timezone.utc)
        )
