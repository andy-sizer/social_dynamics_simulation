"""
From Hunter-Gatherers to Capitalism — Version 1
A transparent agent-based baseline model.

Purpose
-------
Explore how environmental conditions, individual productivity differences,
cooperation/sharing, and competitive effort affect resource inequality in a
mobile hunter-gatherer-style population.

Important scope limits
----------------------
- This is a stylised thought-experiment, not a reconstruction of a named society.
- It models one generation as repeated seasonal rounds, then replaces the
  population with a new cohort. There is no inheritance, private ownership,
  durable wealth, wage labour, or permanent political authority in V1.
- The whole population is divided into temporary sharing camps. Food is
  redistributed within camps; there is no redistribution across camps.
- "Competition" affects effort allocation and resource pressure, not coercion
  or ownership. This is deliberately limited in the baseline.
- Results depend on assumptions and are not empirical predictions.

Run:
    python hunter_gatherer_v1.py
Optional:
    python hunter_gatherer_v1.py --runs 100 --generations 100 --population 200
"""

from __future__ import annotations
import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


@dataclass
class Config:
    population: int = 200
    camps: int = 10
    generations: int = 100
    seasons_per_generation: int = 12
    runs: int = 100
    resource_abundance: float = 1.0       # mean resource supply
    predictability: float = 0.75          # 0 = highly volatile, 1 = highly stable
    concentration: float = 0.35           # 0 = evenly spread, 1 = concentrated patches
    cooperation: float = 0.80             # share fraction of harvest within camp
    competitive_effort: float = 0.20      # extra effort directed toward own harvest
    skill_variation: float = 0.10         # coefficient of variation in foraging skill
    mobility: float = 0.50                # camp reshuffling between seasons
    subsistence_need: float = 1.0         # food units per agent per season
    seed: int = 20261120


def gini(values):
    """Gini coefficient for non-negative values; 0 means equality."""
    x = np.asarray(values, dtype=float)
    x = np.clip(x, 0, None)
    if x.size == 0 or x.sum() == 0:
        return 0.0
    x = np.sort(x)
    n = len(x)
    return float((2 * np.sum((np.arange(1, n + 1) * x)) /
                  (n * x.sum())) - (n + 1) / n)


def make_camps(n, n_camps, rng):
    ids = np.arange(n)
    rng.shuffle(ids)
    return np.array_split(ids, n_camps)


def seasonal_supply(cfg, rng):
    # More predictable environments have lower seasonal volatility.
    volatility = 0.05 + (1.0 - cfg.predictability) * 0.65
    shock = rng.lognormal(mean=-0.5 * volatility**2, sigma=volatility)
    return cfg.resource_abundance * shock


def run_one(cfg, seed):
    rng = np.random.default_rng(seed)
    n = cfg.population
    # Stable but modest differences in foraging skill; mean normalised to 1.
    raw_skill = rng.lognormal(mean=-0.5 * cfg.skill_variation**2,
                              sigma=cfg.skill_variation, size=n)
    skill = raw_skill / raw_skill.mean()

    camps = make_camps(n, cfg.camps, rng)
    records = []

    for gen in range(cfg.generations):
        # New cohort each generation: no inheritance or carry-over of wealth.
        if gen > 0:
            raw_skill = rng.lognormal(mean=-0.5 * cfg.skill_variation**2,
                                      sigma=cfg.skill_variation, size=n)
            skill = raw_skill / raw_skill.mean()
            camps = make_camps(n, cfg.camps, rng)

        for season in range(cfg.seasons_per_generation):
            if season > 0 and cfg.mobility > 0:
                # Mobility mixes a fraction of people among temporary camps.
                all_ids = np.concatenate(camps)
                rng.shuffle(all_ids)
                camps = make_camps(n, cfg.camps, rng)

            supply = seasonal_supply(cfg, rng)
            # Concentration increases camp-level differences in local access.
            camp_shocks = rng.lognormal(
                mean=-0.5 * (cfg.concentration * 0.55)**2,
                sigma=cfg.concentration * 0.55,
                size=cfg.camps
            )
            camp_shocks /= camp_shocks.mean()

            received = np.zeros(n)
            produced = np.zeros(n)
            unmet = np.zeros(n)

            for ci, members in enumerate(camps):
                m = len(members)
                # Competitive effort raises individual harvest slightly but
                # creates diminishing returns at camp level.
                effort = 1.0 + cfg.competitive_effort * (skill[members] - 1.0)
                effort = np.clip(effort, 0.5, 1.5)
                weights = skill[members] * effort
                weights = weights / weights.mean()
                local_pool = supply * camp_shocks[ci] * m
                # Total local productivity is constrained by local ecology.
                gross = local_pool * weights / weights.sum()
                produced[members] = gross

                # A fraction is pooled and shared equally; the rest stays
                # with the producer. Cooperation therefore compresses gaps.
                pooled = cfg.cooperation * gross.sum()
                individual_retained = (1.0 - cfg.cooperation) * gross
                received[members] = individual_retained + pooled / m

            unmet = np.maximum(cfg.subsistence_need - received, 0)
            surplus = np.maximum(received - cfg.subsistence_need, 0)
            # Seasonal resource access after sharing is the main inequality
            # measure; surplus and unmet need are tracked separately.
            season_gini = gini(received)
            records.append({
                "run_seed": seed, "generation": gen + 1,
                "season": season + 1,
                "resource_supply_index": supply,
                "gross_harvest_gini": gini(produced),
                "post_sharing_gini": season_gini,
                "mean_received": float(received.mean()),
                "mean_surplus": float(surplus.mean()),
                "food_insecurity_rate": float(np.mean(unmet > 1e-9)),
                "mean_unmet_need": float(unmet.mean()),
                "camp_access_gini": gini(np.array([received[c].mean() for c in camps]))
            })

    return pd.DataFrame(records)


def run_experiment(cfg):
    frames = []
    for r in range(cfg.runs):
        frames.append(run_one(cfg, cfg.seed + r * 1009))
    return pd.concat(frames, ignore_index=True)


def summarise(df):
    by_gen = df.groupby("generation").agg(
        gross_harvest_gini=("gross_harvest_gini", "mean"),
        post_sharing_gini=("post_sharing_gini", "mean"),
        food_insecurity_rate=("food_insecurity_rate", "mean"),
        mean_surplus=("mean_surplus", "mean"),
        camp_access_gini=("camp_access_gini", "mean")
    ).reset_index()
    return by_gen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=100)
    parser.add_argument("--generations", type=int, default=100)
    parser.add_argument("--population", type=int, default=200)
    parser.add_argument("--output", type=str, default="hg_v1_output")
    args = parser.parse_args()

    cfg = Config(runs=args.runs, generations=args.generations,
                 population=args.population)
    # Keep camp count sensible for smaller test populations.
    cfg.camps = max(2, min(cfg.camps, cfg.population // 2))
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)

    df = run_experiment(cfg)
    summary = summarise(df)
    df.to_csv(output / "season_level_results.csv", index=False)
    summary.to_csv(output / "generation_summary.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(summary["generation"], summary["gross_harvest_gini"],
            label="Before sharing")
    ax.plot(summary["generation"], summary["post_sharing_gini"],
            label="After sharing")
    ax.set(xlabel="Generation", ylabel="Mean Gini coefficient",
           title="Version 1: resource inequality before and after sharing")
    ax.set_ylim(bottom=0)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / "inequality_over_generations.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(summary["generation"], summary["food_insecurity_rate"],
            label="Population below subsistence need")
    ax.set(xlabel="Generation", ylabel="Mean proportion of population",
           title="Version 1: food insecurity")
    ax.set_ylim(0, 1)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / "food_insecurity.png", dpi=160)
    plt.close(fig)

    print("Configuration:", cfg)
    print("\nAverage across all runs and seasons:")
    print(df[["gross_harvest_gini", "post_sharing_gini",
              "food_insecurity_rate", "mean_surplus",
              "camp_access_gini"]].mean().round(4).to_string())
    print("\nFiles written to:", output.resolve())


if __name__ == "__main__":
    main()