"""Reproducible V2.0.5 engineering baseline benchmarks.

Runs the unchanged V2.0.4 model at 10, 100 and 1,000 simulated years.
This measures the existing single-run simulation path, not the sensitivity
experiment pipeline. Peak memory is Python-traced allocation (tracemalloc),
not total process RSS; interpret it accordingly.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import statistics
import sys
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path

PYTHON_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PYTHON_ROOT / "src"
sys.path.insert(0, str(SOURCE_ROOT))

from social_dynamics_simulation.core.validation.input_validation import (  # noqa: E402
    require_integer,
)
from social_dynamics_simulation.legacy.v2.social_dynamics import (  # noqa: E402
    Config,
    run_one,
)

MODEL_PATH = (
    SOURCE_ROOT / "social_dynamics_simulation" / "legacy" / "v2" / "social_dynamics.py"
)
HORIZONS = (10, 100, 1_000)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_config(years: int, population: int, seed: int) -> Config:
    years = require_integer("years", years, minimum=1)
    population = require_integer("population", population, minimum=1)
    seed = require_integer("seed", seed, minimum=0)
    households = min(population, max(1, min(40, population // 5)))
    camps = min(households, max(1, min(10, households // 2)))
    return Config(
        runs=1,
        years=years,
        population=population,
        households=households,
        camps=camps,
        target_population=population,
        seed=seed,
    )


def measure(years: int, population: int, seed: int) -> dict:
    years = require_integer("years", years, minimum=1)
    population = require_integer("population", population, minimum=1)
    seed = require_integer("seed", seed, minimum=0)
    cfg = build_config(years, population, seed)
    tracemalloc.start()
    started = time.perf_counter()
    try:
        frame = run_one(cfg, seed)
        elapsed = time.perf_counter() - started
        _, peak_bytes = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    if len(frame) != years:
        raise RuntimeError(f"Expected {years} annual rows, received {len(frame)}")
    if int(frame["year"].iloc[-1]) != years:
        raise RuntimeError("Simulation did not reach the requested horizon")

    return {
        "horizon_years": years,
        "seed": seed,
        "wall_seconds": elapsed,
        "tracemalloc_peak_bytes": peak_bytes,
        "annual_rows": len(frame),
        "final_population": int(frame["population"].iloc[-1]),
        "final_households": int(frame["households"].iloc[-1]),
        "final_reserve_gini": float(frame["household_reserve_gini"].iloc[-1]),
        "status": "complete",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--population", type=int, default=200)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20261120)
    parser.add_argument("--output", type=Path, default=Path("benchmark-baseline.json"))
    args = parser.parse_args()
    try:
        args.population = require_integer("population", args.population, minimum=1)
        args.repeats = require_integer("repeats", args.repeats, minimum=1)
        args.seed = require_integer("seed", args.seed, minimum=0)
        if not isinstance(args.output, Path) or not str(args.output).strip():
            raise ValueError("output must be a non-empty filesystem path")
    except ValueError as exc:
        parser.error(str(exc))

    trials = []
    summaries = []
    for years in HORIZONS:
        horizon_trials = []
        for repeat in range(args.repeats):
            seed = args.seed + repeat * 7919
            result = measure(years, args.population, seed)
            result["repeat"] = repeat
            trials.append(result)
            horizon_trials.append(result)
            print(
                f"{years:>4} years | repeat {repeat + 1}/{args.repeats} | "
                f"{result['wall_seconds']:.3f}s | "
                f"{result['tracemalloc_peak_bytes'] / (1024 * 1024):.2f} MiB"
            )
        timings = [row["wall_seconds"] for row in horizon_trials]
        peaks = [row["tracemalloc_peak_bytes"] for row in horizon_trials]
        summaries.append(
            {
                "horizon_years": years,
                "repeats": args.repeats,
                "median_wall_seconds": statistics.median(timings),
                "min_wall_seconds": min(timings),
                "max_wall_seconds": max(timings),
                "median_tracemalloc_peak_bytes": statistics.median(peaks),
            }
        )

    report = {
        "project": "Social Dynamics Simulation",
        "release_under_development": "V2.0.5",
        "scientific_model_baseline": "V2.0.4 frozen model",
        "commit_sha": os.environ.get("GITHUB_SHA"),
        "model_sha256": sha256(MODEL_PATH),
        "benchmark_script_sha256": sha256(Path(__file__)),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python": sys.version,
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "workload": {
            "population": args.population,
            "households": build_config(
                HORIZONS[0], args.population, args.seed
            ).households,
            "camps": build_config(HORIZONS[0], args.population, args.seed).camps,
            "seasons_per_year": 4,
            "repeats": args.repeats,
            "base_seed": args.seed,
            "seed_rule": "base_seed + repeat_index * 7919",
            "horizons_years": list(HORIZONS),
        },
        "memory_measurement": (
            "tracemalloc peak Python-traced allocations; not total process RSS"
        ),
        "trials": trials,
        "summary": summaries,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(f"Benchmark report written to {args.output}")


if __name__ == "__main__":
    main()
