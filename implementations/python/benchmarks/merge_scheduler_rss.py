"""Merge independently collected process RSS samples into a scaling report."""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path


def merge_rss(report: dict, samples: list[dict], expected_repeats: int = 3) -> dict:
    indexed: dict[tuple[str, str], list[dict]] = {}
    for sample in samples:
        key = (sample["workload_id"], sample["scheduler_id"])
        indexed.setdefault(key, []).append(sample)

    for workload_result in report["results"]:
        workload = workload_result["workload"]
        workload_id = workload["workload_id"]
        expected_regular = workload["process_count"] * workload["horizon"]
        expected_events = workload["event_count"] - int(
            workload["event_count"] * workload["cancellation_rate"]
        )
        for scheduler_result in workload_result["results"]:
            scheduler_id = scheduler_result["scheduler_id"]
            key = (workload_id, scheduler_id)
            records = indexed.pop(key, [])
            if len(records) != expected_repeats:
                raise ValueError(
                    f"{key}: expected {expected_repeats} RSS samples, got {len(records)}"
                )
            for record in records:
                counts = record["work_counts"]
                if counts["regular_activations"] != expected_regular:
                    raise ValueError(f"{key}: RSS sample recurring count mismatch")
                if counts["event_callbacks"] != expected_events:
                    raise ValueError(f"{key}: RSS sample event count mismatch")
            scheduler_result["isolated_process_rss_samples"] = records
            scheduler_result["median_process_rss_high_water_bytes"] = statistics.median(
                item["rss_high_water_bytes"] for item in records
            )
            scheduler_result["median_process_rss_incremental_high_water_bytes"] = statistics.median(
                item["rss_incremental_high_water_bytes"] for item in records
            )

    if indexed:
        raise ValueError(f"unexpected RSS sample keys: {sorted(indexed)}")
    report["method"]["rss_method"] = (
        "resource.getrusage(RUSAGE_SELF).ru_maxrss from independent Python child "
        "processes launched directly by the shell; Linux KiB converted to bytes. "
        "The pre-workload baseline follows import of only the selected scheduler. "
        "Incremental high-water is after minus before, floored at zero."
    )
    report["method"]["rss_repeats"] = expected_repeats
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--samples", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    samples = [
        json.loads(line)
        for line in args.samples.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    merged = merge_rss(report, samples)
    args.report.write_text(
        json.dumps(merged, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(f"Merged {len(samples)} isolated RSS samples into {args.report}")


if __name__ == "__main__":
    main()
