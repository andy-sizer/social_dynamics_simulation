"""Safe request builder and optional CDS API client for ERA5 pressure-level data.

The command prints a request by default. It submits a download only when
`--submit` is supplied, after the user has accepted the dataset terms and
configured their private CDS API credentials locally.
"""

# ruff: noqa: I001

from __future__ import annotations

import argparse
import json
from datetime import date, timedelta
from pathlib import Path


DATASET_NAME = "reanalysis-era5-pressure-levels"
DEFAULT_AREA = (30.0, 100.0, -5.0, 170.0)
DEFAULT_TIME = ("00:00",)


def build_era5_pressure_level_request(
    *,
    start_date: date,
    end_date: date,
    area: tuple[float, float, float, float] = DEFAULT_AREA,
    times: tuple[str, ...] = DEFAULT_TIME,
) -> dict[str, list[str] | list[float] | str]:
    """Build a bounded ERA5 request without contacting the CDS API.

    CDS date fields are independent lists and form a Cartesian product.
    Restricting a request to one calendar month prevents accidental inclusion
    of unintended dates when a range crosses a month or year boundary.
    Area order is north, west, south, east.
    """
    if type(start_date) is not date or type(end_date) is not date:
        raise TypeError("start_date and end_date must be datetime.date values")
    if start_date > end_date:
        raise ValueError("start_date must not be later than end_date")
    if (start_date.year, start_date.month) != (end_date.year, end_date.month):
        raise ValueError("one request must stay within a single calendar month")

    if len(area) != 4:
        raise ValueError("area must contain north, west, south and east")
    if any(
        isinstance(value, bool) or not isinstance(value, (int, float))
        for value in area
    ):
        raise ValueError("area coordinates must be numeric")
    north, west, south, east = (float(value) for value in area)
    if (
        not -90.0 <= south < north <= 90.0
        or not -180.0 <= west < east <= 360.0
    ):
        raise ValueError("area must be a valid non-wrapping geographic bounding box")

    if not times or len(set(times)) != len(times):
        raise ValueError("times must be a non-empty sequence without duplicates")
    for value in times:
        if (
            not isinstance(value, str)
            or len(value) != 5
            or value[2] != ":"
            or value[3:] != "00"
            or not value[:2].isdigit()
            or not 0 <= int(value[:2]) <= 23
        ):
            raise ValueError("times must contain hourly values in HH:00 format")

    days: list[str] = []
    current = start_date
    while current <= end_date:
        days.append(f"{current.day:02d}")
        current += timedelta(days=1)

    return {
        "product_type": ["reanalysis"],
        "variable": ["u_component_of_wind", "v_component_of_wind"],
        "pressure_level": ["200", "850"],
        "year": [str(start_date.year)],
        "month": [f"{start_date.month:02d}"],
        "day": days,
        "time": list(times),
        "area": [north, west, south, east],
        "data_format": "netcdf",
        "download_format": "unarchived",
    }


def download_era5_pressure_level_data(
    request: dict[str, list[str] | list[float] | str],
    output_path: str | Path,
) -> Path:
    """Submit a CDS request using credentials configured outside the repository."""
    try:
        import cdsapi
    except ImportError as exc:  # pragma: no cover - optional network dependency
        raise ImportError(
            "ERA5 downloading requires the optional 'era5' dependencies"
        ) from exc

    target = Path(output_path)
    if target.exists():
        raise FileExistsError(f"refusing to overwrite existing ERA5 file: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    client = cdsapi.Client()
    client.retrieve(DATASET_NAME, request, str(target))
    return target


def main(argv: list[str] | None = None) -> int:
    """Print a request by default; submit only when --submit is explicit."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-date", type=date.fromisoformat, default=date(2013, 11, 7))
    parser.add_argument("--end-date", type=date.fromisoformat, default=date(2013, 11, 7))
    parser.add_argument("--area", type=float, nargs=4, default=DEFAULT_AREA)
    parser.add_argument("--time", dest="times", action="append")
    parser.add_argument("--all-hours", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("haiyan_era5_pressure_levels_20131107.nc"),
    )
    parser.add_argument(
        "--submit",
        action="store_true",
        help="submit the request (requires accepted CDS terms and local credentials)",
    )
    args = parser.parse_args(argv)

    if args.all_hours and args.times:
        parser.error("--all-hours cannot be combined with repeated --time options")
    times = (
        tuple(f"{hour:02d}:00" for hour in range(24))
        if args.all_hours
        else tuple(args.times or DEFAULT_TIME)
    )
    try:
        request = build_era5_pressure_level_request(
            start_date=args.start_date,
            end_date=args.end_date,
            area=tuple(args.area),
            times=times,
        )
    except (TypeError, ValueError) as exc:
        parser.error(str(exc))

    if not args.submit:
        print(json.dumps(request, indent=2))
        print("Request not submitted. Review it, accept CDS terms, then add --submit.")
        return 0

    target = download_era5_pressure_level_data(request, args.output)
    print(f"ERA5 request completed: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
