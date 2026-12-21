"""Non-gating scale benchmark for the deterministic H0 ledger.

Run from the repository root with:
    PYTHONPATH=implementations/python/src python benchmarks/benchmark_collective_action_h0.py

The script measures validation, ledger construction, summary generation and
peak traced allocation separately. Results are descriptive engineering
measurements, not scientific or empirical model results.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import time
import tracemalloc
from dataclasses import asdict
from pathlib import Path
from typing import Callable

from collective_action_h0 import (
    CommitmentInput,
    ContributionInput,
    CoordinationEventInput,
    DistributionInput,
    EpisodeInput,
    H0Scenario,
    InterestClaimInput,
    InterestGroupInput,
    InterestMembershipInput,
    OutcomeInput,
    ParticipationInput,
    build_h0_ledger,
    summarise_h0,
    validate_scenario,
)


def make_scenario(size: int) -> H0Scenario:
    """Build a valid deterministic fixture with approximately size records."""
    actor_ids = tuple(f"actor-{index:07d}" for index in range(size))
    group_count = max(1, size // 10)
    episode_count = max(1, size // 10)
    groups = tuple(
        InterestGroupInput(f"group-{index:07d}", f"Claim {index}")
        for index in range(group_count)
    )
    episodes = tuple(
        EpisodeInput(
            f"episode-{index:07d}",
            f"Objective {index}",
            0,
            10,
            related_group_ids=(groups[index % group_count].group_id,),
        )
        for index in range(episode_count)
    )
    memberships = tuple(
        InterestMembershipInput(
            f"membership-{index:07d}",
            groups[index % group_count].group_id,
            actor_ids[index],
            0,
            10,
        )
        for index in range(size)
    )
    claims = tuple(
        InterestClaimInput(
            f"claim-{index:07d}",
            groups[index % group_count].group_id,
            f"Claim detail {index}",
            0,
            10,
            actor_positions=((actor_ids[index], "support"),),
        )
        for index in range(size)
    )
    participation = tuple(
        ParticipationInput(
            f"participation-{index:07d}",
            episodes[index % episode_count].episode_id,
            actor_ids[index],
            "ACTIVE",
            1,
            9,
        )
        for index in range(size)
    )
    commitments = tuple(
        CommitmentInput(
            f"commitment-{index:07d}",
            episodes[index % episode_count].episode_id,
            actor_ids[index],
            "Provide input",
            "PROMISED",
            1,
            "unit",
        )
        for index in range(size)
    )
    contributions = tuple(
        ContributionInput(
            f"contribution-{index:07d}",
            episodes[index % episode_count].episode_id,
            actor_ids[index],
            "input",
            "DELIVERED",
            2,
            1,
            "unit",
        )
        for index in range(size)
    )
    events = tuple(
        CoordinationEventInput(
            f"event-{index:07d}",
            episodes[index % episode_count].episode_id,
            1,
            1,
            "RECORDED",
            (actor_ids[index],),
        )
        for index in range(size)
    )
    outcomes = tuple(
        OutcomeInput(
            f"outcome-{index:07d}",
            episodes[index % episode_count].episode_id,
            "RECORDED",
            3,
        )
        for index in range(size)
    )
    distributions = tuple(
        DistributionInput(
            f"distribution-{index:07d}",
            episodes[index % episode_count].episode_id,
            actor_ids[index],
            "effect",
            "OBSERVED",
            3,
            1,
            "unit",
        )
        for index in range(size)
    )
    return H0Scenario(
        actor_ids=actor_ids,
        interest_groups=groups,
        memberships=memberships,
        claims=claims,
        episodes=episodes,
        participation=participation,
        commitments=commitments,
        contributions=contributions,
        coordination_events=events,
        outcomes=outcomes,
        distributions=distributions,
    )


def median_seconds(operation: Callable[[], object], repeats: int) -> float:
    """Return median wall-clock duration across repeated operations."""
    durations = []
    for _ in range(repeats):
        started = time.perf_counter()
        operation()
        durations.append(time.perf_counter() - started)
    return statistics.median(durations)


def peak_build_bytes(scenario: H0Scenario) -> int:
    """Measure peak traced Python allocation for one ledger build."""
    tracemalloc.start()
    try:
        build_h0_ledger(scenario)
        _, peak = tracemalloc.get_traced_memory()
        return peak
    finally:
        tracemalloc.stop()


def benchmark_size(size: int, repeats: int) -> dict[str, int | float]:
    """Measure the H0 operations for one fixture size."""
    scenario = make_scenario(size)
    ledger = build_h0_ledger(scenario)
    summary = summarise_h0(ledger)
    return {
        "actor_count": size,
        "input_record_count": sum(
            len(getattr(scenario, name))
            for name in (
                "interest_groups",
                "memberships",
                "claims",
                "episodes",
                "participation",
                "commitments",
                "contributions",
                "coordination_events",
                "outcomes",
                "distributions",
            )
        ),
        "validation_median_seconds": median_seconds(
            lambda: validate_scenario(scenario), repeats
        ),
        "ledger_build_median_seconds": median_seconds(
            lambda: build_h0_ledger(scenario), repeats
        ),
        "summary_median_seconds": median_seconds(
            lambda: summarise_h0(ledger), repeats
        ),
        "build_peak_traced_bytes": peak_build_bytes(scenario),
        "summary_episode_count": summary.episode_count,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=(100, 1_000, 5_000),
        help="actor counts to benchmark (default: 100 1000 5000)",
    )
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    if args.repeats < 1 or any(size < 1 for size in args.sizes):
        parser.error("sizes and repeats must be positive integers")

    results = [benchmark_size(size, args.repeats) for size in args.sizes]
    columns = list(asdict(results[0]).keys()) if False else list(results[0])
    writer = csv.DictWriter(__import__("sys").stdout, fieldnames=columns)
    writer.writeheader()
    writer.writerows(results)
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as output:
            file_writer = csv.DictWriter(output, fieldnames=columns)
            file_writer.writeheader()
            file_writer.writerows(results)


if __name__ == "__main__":
    main()
