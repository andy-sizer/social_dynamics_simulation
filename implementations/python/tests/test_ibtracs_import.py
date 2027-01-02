"""Tests for loss-preserving IBTrACS CSV ingestion."""

from io import StringIO

import pytest

from social_dynamics_simulation.environment.storms.ibtracs import (
    read_ibtracs_csv,
)


HEADER = (
    "SID,SEASON,BASIN,NAME,ISO_TIME,LAT,LON,NATURE,TRACK_TYPE,"
    "WMO_WIND,WMO_PRES,USA_WIND"
)
UNITS = (
    " , , , , , degrees_north,degrees_east, , , knots,mb,knots"
)


def csv_text(data: str) -> StringIO:
    return StringIO(f"{HEADER}\n{UNITS}\n{data}")


def test_reader_skips_units_row_and_retains_agency_fields_without_precedence():
    rows = read_ibtracs_csv(
        csv_text(
            "WP012013,2013,WP,HAIYAN,2013-11-07 00:00:00,10.0,150.0,"
            "TS, main,90,930,95\n"
        )
    )

    assert len(rows) == 1
    item = rows[0]
    assert item.storm_id == "WP012013"
    assert item.timestamp.isoformat() == "2013-11-07T00:00:00+00:00"
    assert item.latitude == 10.0
    assert item.longitude == 150.0
    assert item.agency_value("WMO_WIND") == "90"
    assert item.agency_value("USA_WIND") == "95"
    assert item.agency_value("WMO_PRES") == "930"


def test_reader_preserves_missing_coordinates_and_blank_agency_values():
    rows = read_ibtracs_csv(
        csv_text(
            "WP012013,2013,WP,HAIYAN,2013-11-07T03:00:00Z,,,TS,main,,,"
        )
    )

    assert rows[0].latitude is None
    assert rows[0].longitude is None
    assert rows[0].agency_value("WMO_WIND") is None


@pytest.mark.parametrize(
    "data",
    [
        " ,2013,WP,HAIYAN,2013-11-07T00:00:00Z,10,150,TS,main,90,930,95",
        "WP012013,2013,WP,HAIYAN,not-a-time,10,150,TS,main,90,930,95",
        "WP012013,2013,WP,HAIYAN,2013-11-07T00:00:00Z,91,150,TS,main,90,930,95",
        "WP012013,2013,WP,HAIYAN,2013-11-07T00:00:00Z,10,181,TS,main,90,930,95",
    ],
)
def test_reader_rejects_malformed_identity_time_or_coordinates(data):
    with pytest.raises(ValueError, match="invalid IBTrACS observation"):
        read_ibtracs_csv(csv_text(data))


def test_reader_rejects_missing_required_columns():
    with pytest.raises(ValueError, match="missing columns"):
        read_ibtracs_csv(StringIO("SID,SEASON,ISO_TIME\n"))
