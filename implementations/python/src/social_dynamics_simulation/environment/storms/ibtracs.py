"""CSV ingestion for agency-specific NOAA IBTrACS v04r01 best tracks."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import IO, Literal

from social_dynamics_simulation.environment.storms.track import (
    TropicalCycloneObservation,
    TropicalCycloneTrack,
)

AgencySeries = Literal["USA", "WMO"]
_KNOTS_TO_METRES_PER_SECOND = 0.5144444444444445
_WMO_WIND_AVERAGING_PERIOD_SECONDS = {
    "hurdat/atcf": 60,
    "tokyo": 600,
    "newdelhi": 180,
    "reunion": 600,
    "bom": 600,
    "nadi": 600,
    "wellington": 600,
}
_MISSING_VALUES = {"", "-999", "-9999", "nan", "na", "n/a", "none"}


def _missing(value: str | None) -> bool:
    return value is None or value.strip().lower() in _MISSING_VALUES


def _number(row: dict[str, str], column: str) -> float | None:
    raw = row.get(column)
    if _missing(raw):
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Invalid numeric value in IBTrACS {column}: {raw}") from error
    if not math.isfinite(value):
        return None
    return value


def _timestamp(row: dict[str, str]) -> datetime:
    raw = row.get("ISO_TIME", "")
    if _missing(raw):
        raise ValueError("IBTrACS row is missing required ISO_TIME")
    try:
        parsed = datetime.fromisoformat(raw.strip().replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(f"Invalid IBTrACS ISO_TIME: {raw}") from error
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _agency_name(row: dict[str, str], series: AgencySeries) -> str:
    column = "USA_AGENCY" if series == "USA" else "WMO_AGENCY"
    value = row.get(column, "").strip()
    return value or f"{series}_UNSPECIFIED"


def _columns_for(series: AgencySeries) -> tuple[str, str, str, str]:
    if series == "USA":
        return "USA_LAT", "USA_LON", "USA_WIND", "USA_PRES"
    return "LAT", "LON", "WMO_WIND", "WMO_PRES"


def read_ibtracs_tracks(
    source: str | Path | IO[str],
    *,
    agency_series: AgencySeries,
    source_version: str = "v04r01",
    source_agency: str | None = None,
    track_type: str | None = None,
) -> tuple[TropicalCycloneTrack, ...]:
    """Read tracks partitioned by storm, reporting agency and TRACK_TYPE.

    NOAA's second CSV row contains units and is skipped. USA and WMO field
    families are never mixed. Common STORM_SPEED/STORM_DIR track-motion fields
    are retained separately from agency-specific intensity. Missing positions
    skip a row; missing measurements remain None. Duplicate timestamps within
    one selected track are rejected.
    """
    if agency_series not in ("USA", "WMO"):
        raise ValueError("agency_series must be 'USA' or 'WMO'")
    if not isinstance(source_version, str) or not source_version.strip():
        raise ValueError("source_version must be a non-empty string")
    if source_agency is not None and not source_agency.strip():
        raise ValueError("source_agency must be non-empty when provided")
    if track_type is not None and not track_type.strip():
        raise ValueError("track_type must be non-empty when provided")

    close_after = False
    if isinstance(source, (str, Path)):
        stream = Path(source).open("r", encoding="utf-8-sig", newline="")
        close_after = True
    else:
        stream = source

    try:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError("IBTrACS CSV is missing its header row")
        reader.fieldnames = [
            name.lstrip("\ufeff").strip() for name in reader.fieldnames
        ]
        lat_col, lon_col, wind_col, pressure_col = _columns_for(agency_series)
        agency_col = "USA_AGENCY" if agency_series == "USA" else "WMO_AGENCY"
        required = {
            "SID",
            "NAME",
            "BASIN",
            "ISO_TIME",
            "TRACK_TYPE",
            lat_col,
            lon_col,
            wind_col,
            pressure_col,
            agency_col,
        }
        missing = required.difference(reader.fieldnames)
        if missing:
            raise ValueError(
                "IBTrACS CSV is missing required columns: " + ", ".join(sorted(missing))
            )

        next(reader, None)
        grouped: dict[tuple[str, str, str], list[TropicalCycloneObservation]] = (
            defaultdict(list)
        )
        metadata: dict[tuple[str, str, str], tuple[str | None, str | None]] = {}

        for row_number, row in enumerate(reader, start=3):
            storm_id = row.get("SID", "").strip()
            if _missing(storm_id):
                raise ValueError(f"IBTrACS row {row_number} is missing SID")
            agency = _agency_name(row, agency_series)
            current_track_type = row.get("TRACK_TYPE", "").strip()
            if _missing(current_track_type):
                raise ValueError(f"IBTrACS row {row_number} is missing TRACK_TYPE")
            if source_agency is not None and agency != source_agency:
                continue
            if track_type is not None and current_track_type != track_type:
                continue

            latitude = _number(row, lat_col)
            longitude = _number(row, lon_col)
            if latitude is None or longitude is None:
                continue
            wind_knots = _number(row, wind_col)
            pressure_mb = _number(row, pressure_col)
            if wind_knots is not None and wind_knots < 0:
                raise ValueError(f"IBTrACS row {row_number} has negative wind")
            if pressure_mb is not None and pressure_mb <= 0:
                raise ValueError(f"IBTrACS row {row_number} has non-positive pressure")

            if wind_knots is None:
                averaging_period = None
            elif agency_series == "USA":
                averaging_period = 60
            else:
                averaging_period = _WMO_WIND_AVERAGING_PERIOD_SECONDS.get(
                    agency.lower()
                )

            rmw_nm = _number(row, "USA_RMW") if agency_series == "USA" else None
            translation_speed_knots = _number(row, "STORM_SPEED")
            translation_bearing = _number(row, "STORM_DIR")
            if translation_speed_knots is not None and translation_speed_knots < 0:
                raise ValueError(
                    f"IBTrACS row {row_number} has negative STORM_SPEED"
                )
            if translation_bearing is not None and not 0 <= translation_bearing <= 360:
                raise ValueError(
                    f"IBTrACS row {row_number} has invalid STORM_DIR"
                )
            if translation_bearing is not None:
                translation_bearing %= 360.0

            observation = TropicalCycloneObservation(
                observed_at=_timestamp(row),
                latitude_degrees=latitude,
                longitude_degrees=longitude,
                source_agency=agency,
                maximum_sustained_wind_m_s=(
                    wind_knots * _KNOTS_TO_METRES_PER_SECOND
                    if wind_knots is not None
                    else None
                ),
                wind_averaging_period_seconds=averaging_period,
                central_pressure_pa=(
                    pressure_mb * 100.0 if pressure_mb is not None else None
                ),
                radius_maximum_winds_m=(
                    rmw_nm * 1852.0 if rmw_nm is not None else None
                ),
                translation_speed_m_s=(
                    translation_speed_knots * _KNOTS_TO_METRES_PER_SECOND
                    if translation_speed_knots is not None
                    else None
                ),
                translation_bearing_degrees=translation_bearing,
                source_record_id=(
                    f"{storm_id}:{row.get('ISO_TIME', '').strip()}:"
                    f"{agency}:{current_track_type}"
                ),
                coordinate_source=(
                    "IBTrACS USA_LAT/USA_LON"
                    if agency_series == "USA"
                    else "IBTrACS merged LAT/LON"
                ),
            )
            key = (storm_id, agency, current_track_type)
            grouped[key].append(observation)
            metadata[key] = (
                row.get("NAME", "").strip() or None,
                row.get("BASIN", "").strip() or None,
            )

        tracks = []
        for (storm_id, agency, current_track_type), observations in sorted(
            grouped.items()
        ):
            ordered = tuple(sorted(observations, key=lambda item: item.observed_at))
            tracks.append(
                TropicalCycloneTrack(
                    storm_id=storm_id,
                    source_dataset="IBTrACS",
                    source_version=source_version,
                    observations=ordered,
                    storm_name=metadata[(storm_id, agency, current_track_type)][0],
                    basin=metadata[(storm_id, agency, current_track_type)][1],
                    source_series=agency_series,
                    track_type=current_track_type,
                )
            )
        return tuple(tracks)
    finally:
        if close_after:
            stream.close()
