"""Isolated-process memory and phase profile for the mixed-hazard workload.

Run from the repository root:
    python implementations/python/benchmarks/run_environmental_hazard_isolated_profile.py

Each matrix case runs in its own fresh child process. This makes the reported
ru_maxrss high-water mark attributable to one workload configuration rather
than to all cases accumulated in one benchmark process.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from run_environmental_hazard_stress import (
    parse_int_list,
    peak_rss_bytes,
    run_case,
)


def run_worker(rows: int, horizon: int, events_per_family: int, repeats: int) -> int:
    rss_before = peak_rss_bytes()
    result = run_case(
        horizon=horizon,
        events_per_family=events_per_family,
        rows=rows,
        columns=rows,
        repeats=repeats,
    )
    rss_after = peak_rss_bytes()
    result["process_peak_rss_bytes_before_case"] = rss_before
    result["process_peak_rss_bytes_after_case"] = rss_after
    result["process_peak_rss_growth_bytes"] = (
        max(0, rss_after - rss_before)
        if rss_before is not None and rss_after is not None
        else None
    )
    print(json.dumps(result, sort_keys=True))
    return 0


def run_isolated_case(
    *, rows: int, horizon: int, events_per_family: int, repeats: int
) -> dict:
    command = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--worker",
        "--worker-rows",
        str(rows),
        "--worker-horizon",
        str(horizon),
        "--worker-events-per-family",
        str(events_per_family),
        "--worker-repeats",
        str(repeats),
    ]
    completed = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        timeout=1_800,
    )
    return json.loads(completed.stdout)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizons", type=parse_int_list, default=(1_000, 5_000))
    parser.add_argument(
        "--events-per-family", type=parse_int_list, default=(10, 25)
    )
    parser.add_argument("--grid-sizes", type=parse_int_list, default=(16, 32))
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--worker-rows", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--worker-horizon", type=int, help=argparse.SUPPRESS)
    parser.add_argument(
        "--worker-events-per-family", type=int, help=argparse.SUPPRESS
    )
    parser.add_argument("--worker-repeats", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.worker:
        worker_values = (
            args.worker_rows,
            args.worker_horizon,
            args.worker_events_per_family,
            args.worker_repeats,
        )
        if any(value is None for value in worker_values):
            parser.error("worker mode requires all worker parameters")
        if (
            args.worker_rows < 4
            or not 10 <= args.worker_horizon <= 10_000
            or args.worker_events_per_family < 2
            or args.worker_repeats < 1
        ):
            parser.error("invalid worker parameters")
        return run_worker(*worker_values)

    if args.repeats < 1:
        parser.error("--repeats must be at least 1")
    if any(horizon < 10 or horizon > 10_000 for horizon in args.horizons):
        parser.error("horizons must be between 10 and 10000")
    if any(count < 2 for count in args.events_per_family):
        parser.error("events-per-family values must be at least 2")
    if any(size < 4 for size in args.grid_sizes):
        parser.error("grid sizes must be at least 4")

    results = []
    for size in args.grid_sizes:
        for horizon in args.horizons:
            for event_count in args.events_per_family:
                results.append(
                    run_isolated_case(
                        rows=size,
                        horizon=horizon,
                        events_per_family=event_count,
                        repeats=args.repeats,
                    )
                )

    report = {
        "schema_version": "sds-mixed-hazard-isolated-profile-v1",
        "commit_sha": os.environ.get("GITHUB_SHA"),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "repeats_per_case": args.repeats,
        "isolation_note": (
            "Every matrix case runs in a fresh child process. ru_maxrss is "
            "therefore isolated to one workload configuration, although it "
            "includes interpreter/import baseline and is not a sampled RSS "
            "time series. process_peak_rss_growth_bytes is the difference "
            "between pre-workload and post-workload high-water marks."
        ),
        "phase_note": (
            "Event scheduling and backend start are timed separately. "
            "Advance and final complete-history observation are also timed. "
            "The schedule/start combined field is retained for comparison "
            "with the earlier benchmark."
        ),
        "representation_note": (
            "The cyclone uses the existing storm lifecycle. The other six "
            "hazard families are prescribed/observed event records. This "
            "benchmark measures software execution and history overhead, not "
            "physical hazard propagation or cross-hazard coupling."
        ),
        "results": results,
    }
    encoded = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded + "\n", encoding="utf-8")
    else:
        print(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
