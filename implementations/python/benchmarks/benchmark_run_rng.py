"""Reproducible microbenchmarks for the run-owned V3 RNG implementation.

These are descriptive measurements, not CI performance gates. They isolate
common RNG operations and deliberately do not select or rank schedulers.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

PYTHON_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PYTHON_ROOT / "src"
sys.path.insert(0, str(SOURCE_ROOT))

from social_dynamics_simulation.core.randomness import (  # noqa: E402
    RandomStream,
    RunRandomStreams,
)

BENCHMARK_SCHEMA_VERSION = "sds-rng-benchmark-v1"


def _measure(
    prepare: Callable[[], object],
    action: Callable[[object], int],
    *,
    operations: int,
    repeats: int,
) -> dict[str, object]:
    """Measure an action repeatedly and require deterministic checksums."""
    elapsed_samples: list[float] = []
    checksums: list[int] = []
    for _ in range(repeats):
        subject = prepare()
        started = time.perf_counter()
        checksum = action(subject)
        elapsed = time.perf_counter() - started
        elapsed_samples.append(elapsed)
        checksums.append(checksum)

    if len(set(checksums)) != 1:
        raise AssertionError("benchmark operation produced non-repeatable checksums")
    median_seconds = statistics.median(elapsed_samples)
    return {
        "operations": operations,
        "median_seconds": median_seconds,
        "operations_per_second": operations / median_seconds,
        "checksum_hex": f"{checksums[0]:016x}",
        "samples_seconds": elapsed_samples,
    }


def run_benchmarks(
    *, seed: int = 123456789, draws: int = 20_000, repeats: int = 5
) -> dict[str, object]:
    """Measure stream draws, path lookup, entity stream creation and snapshots."""
    if type(seed) is not int or not 0 <= seed < (1 << 128):
        raise ValueError("seed must be an unsigned 128-bit integer")
    if type(draws) is not int or draws < 1:
        raise ValueError("draws must be a positive integer")
    if type(repeats) is not int or repeats < 1:
        raise ValueError("repeats must be a positive integer")

    stream_count = min(draws, 10_000)

    def prepare_single() -> RandomStream:
        return RunRandomStreams(seed).stream("bench.raw")

    def draw_single(stream: RandomStream) -> int:
        checksum = 0
        for _ in range(draws):
            checksum ^= stream.next_uint64()
        return checksum

    def prepare_lookup() -> RunRandomStreams:
        return RunRandomStreams(seed)

    def lookup_and_draw(streams: RunRandomStreams) -> int:
        checksum = 0
        for _ in range(draws):
            checksum ^= streams.stream("bench.lookup", 0).next_uint64()
        return checksum

    def prepare_entities() -> RunRandomStreams:
        return RunRandomStreams(seed)

    def create_entity_streams(streams: RunRandomStreams) -> int:
        checksum = 0
        for entity_id in range(draws):
            checksum ^= streams.stream("bench.entity", entity_id).next_uint64()
        return checksum

    def prepare_snapshot() -> RunRandomStreams:
        streams = RunRandomStreams(seed)
        for stream_id in range(stream_count):
            streams.stream("bench.snapshot", stream_id).next_uint64()
        return streams

    def serialize_snapshot(streams: RunRandomStreams) -> int:
        return len(streams.to_snapshot_json())

    cases = {
        "reused_stream_uint64": _measure(
            prepare_single,
            draw_single,
            operations=draws,
            repeats=repeats,
        ),
        "named_stream_lookup_and_uint64": _measure(
            prepare_lookup,
            lookup_and_draw,
            operations=draws,
            repeats=repeats,
        ),
        "per_entity_stream_create_and_uint64": _measure(
            prepare_entities,
            create_entity_streams,
            operations=draws,
            repeats=repeats,
        ),
        "materialized_stream_snapshot_json": _measure(
            prepare_snapshot,
            serialize_snapshot,
            operations=stream_count,
            repeats=repeats,
        ),
    }
    return {
        "schema_version": BENCHMARK_SCHEMA_VERSION,
        "algorithm_id": "philox4x64",
        "algorithm_version": "10",
        "seed": str(seed),
        "draws": draws,
        "repeats": repeats,
        "snapshot_stream_count": stream_count,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "commit_sha": os.environ.get("SDS_COMMIT_SHA"),
        "workflow_sha": os.environ.get("GITHUB_SHA"),
        "cases": cases,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=123456789)
    parser.add_argument("--draws", type=int, default=20_000)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()

    report = run_benchmarks(seed=args.seed, draws=args.draws, repeats=args.repeats)
    encoded = json.dumps(report, indent=2, sort_keys=True)
    if args.json_out is not None:
        args.json_out.write_text(encoded + "\n", encoding="utf-8")
    print(encoded)


if __name__ == "__main__":
    main()
