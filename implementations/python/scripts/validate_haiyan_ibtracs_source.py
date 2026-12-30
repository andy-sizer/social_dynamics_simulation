"""Extract and validate Haiyan from the official NOAA IBTrACS WP CSV.

The report records source and subset checksums, agency-specific track counts,
and row-level comparisons without merging USA and WMO values.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from social_dynamics_simulation.environment.storms.ibtracs import read_ibtracs_tracks

SID = "2013306N07162"
KNOTS_TO_M_S = 0.5144444444444445
WMO_PERIODS = {
    "hurdat/atcf": 60,
    "tokyo": 600,
    "newdelhi": 180,
    "reunion": 600,
    "bom": 600,
    "nadi": 600,
    "wellington": 600,
}
MISSING = {"", "-999", "-9999", "nan", "na", "n/a", "none"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def number(value: str | None) -> float | None:
    if value is None or value.strip().lower() in MISSING:
        return None
    parsed = float(value)
    return parsed if math.isfinite(parsed) else None


def utc(value: str) -> str:
    return (
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        .astimezone(timezone.utc)
        .isoformat()
    )


def close(actual: float | None, expected: float | None, label: str) -> None:
    if actual is None or expected is None:
        if actual is not expected:
            raise AssertionError(f"{label}: missing-value mismatch")
        return
    if not math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12):
        raise AssertionError(f"{label}: parsed {actual!r}, source-derived {expected!r}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    subset = args.output / "haiyan_ibtracs_v04r01_wp.csv"

    selected: list[dict[str, str]] = []
    with args.source.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        header = next(reader)
        units = next(reader)
        sid_index = header.index("SID")
        with subset.open("w", encoding="utf-8", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(header)
            writer.writerow(units)
            for values in reader:
                if len(values) != len(header):
                    raise ValueError(
                        f"source row has {len(values)} fields; expected {len(header)}"
                    )
                if values[sid_index] == SID:
                    writer.writerow(values)
                    selected.append(dict(zip(header, values, strict=True)))

    if not selected:
        raise AssertionError(f"official WP source contains no rows for {SID}")

    expected_by_series: dict[
        str, dict[tuple[str, str, str], dict[str, float | None]]
    ] = {
        "USA": {},
        "WMO": {},
    }
    for row in selected:
        track_type = row["TRACK_TYPE"].strip()
        timestamp = utc(row["ISO_TIME"].strip())
        for series in ("USA", "WMO"):
            agency_column = "USA_AGENCY" if series == "USA" else "WMO_AGENCY"
            agency = row.get(agency_column, "").strip() or f"{series}_UNSPECIFIED"
            lat_column, lon_column = (
                ("USA_LAT", "USA_LON") if series == "USA" else ("LAT", "LON")
            )
            latitude, longitude = (
                number(row.get(lat_column)),
                number(row.get(lon_column)),
            )
            if latitude is None or longitude is None:
                continue
            wind_column, pressure_column = (
                ("USA_WIND", "USA_PRES")
                if series == "USA"
                else ("WMO_WIND", "WMO_PRES")
            )
            wind, pressure = (
                number(row.get(wind_column)),
                number(row.get(pressure_column)),
            )
            rmw = number(row.get("USA_RMW")) if series == "USA" else None
            translation_speed = number(row.get("STORM_SPEED"))
            translation_bearing = number(row.get("STORM_DIR"))
            if translation_speed is not None and translation_speed < 0:
                raise AssertionError("source contains negative STORM_SPEED")
            if translation_bearing is not None and not 0 <= translation_bearing <= 360:
                raise AssertionError("source contains invalid STORM_DIR")
            if translation_bearing is not None:
                translation_bearing %= 360.0
            key = (timestamp, agency, track_type)
            if key in expected_by_series[series]:
                raise AssertionError(f"duplicate source record key: {series} {key}")
            expected_by_series[series][key] = {
                "latitude": latitude,
                "longitude": longitude,
                "wind_m_s": None if wind is None else wind * KNOTS_TO_M_S,
                "pressure_pa": None if pressure is None else pressure * 100.0,
                "rmw_m": None if rmw is None else rmw * 1852.0,
                "translation_speed_m_s": (
                    None
                    if translation_speed is None
                    else translation_speed * KNOTS_TO_M_S
                ),
                "translation_bearing_degrees": translation_bearing,
            }

    series_reports = {}
    for series in ("USA", "WMO"):
        tracks = read_ibtracs_tracks(subset, agency_series=series)
        parsed = {}
        for track in tracks:
            if track.storm_id != SID:
                raise AssertionError("parser returned an unexpected storm ID")
            for observation in track.observations:
                key = (
                    observation.observed_at.isoformat(),
                    observation.source_agency,
                    track.track_type,
                )
                if key in parsed:
                    raise AssertionError(f"duplicate parsed record key: {series} {key}")
                parsed[key] = observation
        expected = expected_by_series[series]
        if set(parsed) != set(expected):
            raise AssertionError(
                f"{series} record keys differ: "
                f"missing={sorted(set(expected) - set(parsed))[:5]}, "
                f"extra={sorted(set(parsed) - set(expected))[:5]}"
            )
        for key, observation in parsed.items():
            source = expected[key]
            close(
                observation.latitude_degrees,
                source["latitude"],
                f"{series} {key} latitude",
            )
            close(
                observation.longitude_degrees,
                source["longitude"],
                f"{series} {key} longitude",
            )
            close(
                observation.maximum_sustained_wind_m_s,
                source["wind_m_s"],
                f"{series} {key} wind",
            )
            close(
                observation.central_pressure_pa,
                source["pressure_pa"],
                f"{series} {key} pressure",
            )
            close(
                observation.radius_maximum_winds_m,
                source["rmw_m"],
                f"{series} {key} RMW",
            )
            close(
                observation.translation_speed_m_s,
                source["translation_speed_m_s"],
                f"{series} {key} translation speed",
            )
            close(
                observation.translation_bearing_degrees,
                source["translation_bearing_degrees"],
                f"{series} {key} translation bearing",
            )
            if observation.wind_averaging_period_seconds is not None:
                expected_period = (
                    60 if series == "USA" else WMO_PERIODS.get(key[1].lower())
                )
                if observation.wind_averaging_period_seconds != expected_period:
                    raise AssertionError(
                        f"{series} {key}: wind averaging period mismatch"
                    )
        series_reports[series] = {
            "track_count": len(tracks),
            "observation_count": len(parsed),
            "agency_counts": dict(Counter(key[1] for key in parsed)),
            "track_type_counts": dict(Counter(key[2] for key in parsed)),
            "first_observation_utc": min(key[0] for key in parsed),
            "last_observation_utc": max(key[0] for key in parsed),
            "row_by_row_source_comparison": "passed",
        }

    report = {
        "status": "passed",
        "dataset": "NOAA/NCEI IBTrACS v04r01 Western Pacific CSV",
        "source_url": (
            "https://www.ncei.noaa.gov/data/international-best-track-archive-for-"
            "climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.WP.list.v04r01.csv"
        ),
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "storm_sid": SID,
        "source_file": args.source.name,
        "source_file_bytes": args.source.stat().st_size,
        "source_sha256": sha256(args.source),
        "storm_subset_file": subset.name,
        "storm_subset_bytes": subset.stat().st_size,
        "storm_subset_sha256": sha256(subset),
        "source_rows_for_storm_including_units_header_excluded": len(selected),
        "series": series_reports,
        "interpretation": [
            "USA and WMO series are parsed and compared independently.",
            "Wind values retain agency-specific averaging-period metadata.",
            "STORM_SPEED and STORM_DIR are retained as common track-motion fields, separate from agency-specific wind estimates.",
            "Missing measurements remain missing; rows without selected-series coordinates are excluded by the parser.",
            "This verifies ingestion consistency with this source file, not meteorological accuracy or model reproduction.",
        ],
    }
    report_path = args.output / "haiyan_ibtracs_ingestion_report.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
