"""Tests for the tropical-cyclone observation and track input contract."""

from datetime import datetime, timedelta, timezone

import pytest

from social_dynamics_simulation.environment.storms.track import (
    TropicalCycloneObservation,
    TropicalCycloneTrack,
)


def make_observation(**overrides):
    values = {
        "observed_at": datetime(2013, 11, 7, 12, tzinfo=timezone.utc),
        "latitude_degrees": 11.5,
        "longitude_degrees": 125.0,
        "source_agency": "JTWC",
        "maximum_sustained_wind_m_s": 80.0,
        "wind_averaging_period_seconds": 60,
        "central_pressure_pa": 89000.0,
        "radius_maximum_winds_m": 20000.0,
        "source_record_id": "WP312013",
    }
    values.update(overrides)
    return TropicalCycloneObservation(**values)


def make_track(observations=None, **overrides):
    values = {
        "storm_id": "2013306N07162",
        "source_dataset": "IBTrACS",
        "source_version": "v04r01",
        "observations": (
            make_observation(),
            make_observation(
                observed_at=datetime(2013, 11, 7, 15, tzinfo=timezone.utc)
            ),
        )
        if observations is None
        else observations,
        "storm_name": "Haiyan",
        "basin": "Western North Pacific",
    }
    values.update(overrides)
    return TropicalCycloneTrack(**values)


def test_observation_normalises_timestamp_to_utc() -> None:
    local_time = datetime(2013, 11, 7, 20, tzinfo=timezone(timedelta(hours=8)))
    assert make_observation(observed_at=local_time).observed_at == datetime(
        2013, 11, 7, 12, tzinfo=timezone.utc
    )


def test_observation_preserves_wind_convention_and_provenance() -> None:
    observation = make_observation()
    assert observation.maximum_sustained_wind_m_s == 80.0
    assert observation.wind_averaging_period_seconds == 60
    assert observation.source_agency == "JTWC"
    assert observation.source_record_id == "WP312013"


def test_observation_allows_missing_physical_measurements() -> None:
    observation = make_observation(
        maximum_sustained_wind_m_s=None,
        wind_averaging_period_seconds=None,
        central_pressure_pa=None,
        radius_maximum_winds_m=None,
    )
    assert observation.maximum_sustained_wind_m_s is None
    assert observation.central_pressure_pa is None
    assert observation.radius_maximum_winds_m is None


@pytest.mark.parametrize(
    "overrides",
    [
        {"observed_at": datetime(2013, 11, 7, 12)},
        {"latitude_degrees": -91.0},
        {"latitude_degrees": 91.0},
        {"longitude_degrees": -181.0},
        {"longitude_degrees": 181.0},
        {"maximum_sustained_wind_m_s": -1.0},
        {"maximum_sustained_wind_m_s": float("nan")},
        {"maximum_sustained_wind_m_s": True},
        {"wind_averaging_period_seconds": 0},
        {"wind_averaging_period_seconds": True},
        {"central_pressure_pa": 0.0},
        {"radius_maximum_winds_m": -1.0},
        {"source_agency": " "},
        {"source_record_id": " "},
    ],
)
def test_invalid_observations_are_rejected(overrides) -> None:
    with pytest.raises(ValueError):
        make_observation(**overrides)


@pytest.mark.parametrize(
    "overrides",
    [
        {"storm_id": ""},
        {"source_dataset": " "},
        {"source_version": ""},
        {"storm_name": " "},
        {"basin": ""},
        {"observations": ()},
        {"observations": []},
        {"observations": ("not an observation",)},
    ],
)
def test_invalid_tracks_are_rejected(overrides) -> None:
    with pytest.raises(ValueError):
        make_track(**overrides)


def test_track_requires_strictly_increasing_observation_times() -> None:
    first = make_observation()
    duplicate = make_observation()
    earlier = make_observation(
        observed_at=datetime(2013, 11, 7, 9, tzinfo=timezone.utc)
    )
    with pytest.raises(ValueError, match="strictly time-ordered"):
        make_track(observations=(first, duplicate))
    with pytest.raises(ValueError, match="strictly time-ordered"):
        make_track(observations=(first, earlier))


def test_track_preserves_gaps_without_implicit_interpolation() -> None:
    first = make_observation()
    later = make_observation(observed_at=datetime(2013, 11, 8, 12, tzinfo=timezone.utc))
    track = make_track(observations=(first, later))
    assert track.observations == (first, later)
    assert track.observations[1].observed_at - track.observations[
        0
    ].observed_at == timedelta(hours=24)


def test_track_rejects_mixed_reporting_agencies() -> None:
    first = make_observation()
    second = make_observation(
        observed_at=datetime(2013, 11, 7, 15, tzinfo=timezone.utc),
        source_agency="ATCF",
    )
    with pytest.raises(ValueError, match="one source agency"):
        make_track(observations=(first, second))
