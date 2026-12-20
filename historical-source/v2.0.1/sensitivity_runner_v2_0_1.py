"""Reproducible sensitivity experiments for Social Dynamics Simulation V2.0.1.

This runner imports the corrected V2.0.1 model; the original V2 reference is untouched. It writes run-level,
annual, and condition-level CSV files plus sensitivity plots and a manifest.

Example (quick smoke test):
  python sensitivity_runner_v2_0_1.py --runs 3 --years 5 --output smoke_results

Full first-pass one-factor-at-a-time study:
  python sensitivity_runner_v2_0_1.py --runs 30 --years 100 --output v2_sensitivity_results

Requires numpy, pandas, matplotlib. Place beside social_dynamics_v2_0_1.py.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import json
import math
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

MODEL_FILE = Path(__file__).with_name("social_dynamics_v2_0_1.py")
SPEC = importlib.util.spec_from_file_location("v2_reviewed", MODEL_FILE)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"Cannot load reviewed V2 model at {MODEL_FILE}")
V2 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = V2
SPEC.loader.exec_module(V2)

# Levels are deliberately explicit and documented. Resource abundance uses
# multipliers of its V2 baseline; other levels are absolute Config values.
FACTORS = {
    "resource_abundance_multiplier": [0.75, 0.90, 1.00, 1.10, 1.25],
    "predictability": [0.25, 0.50, 0.75, 0.90, 1.00],
    "concentration": [0.00, 0.125, 0.25, 0.375, 0.50],
    "mobility": [0.00, 0.25, 0.50, 0.75, 1.00],
    "cooperation": [0.00, 0.25, 0.50, 0.75, 1.00],
    "sanction_strength": [0.00, 0.25, 0.50, 0.75, 1.00],
    "spoilage_rate": [0.00, 0.06, 0.12, 0.18, 0.24],
    "storage_capacity_per_adult": [2.5, 3.75, 5.0, 6.25, 7.5],
    "annual_mortality": [0.010, 0.0175, 0.025, 0.0325, 0.040],
    "annual_birth_probability": [0.015, 0.025, 0.035, 0.045, 0.055],
    "competitive_effort": [0.00, 0.075, 0.15, 0.225, 0.30],
    "skill_variation": [0.00, 0.06, 0.12, 0.18, 0.24],
}
METRICS = [
    "household_reserve_gini", "top_10pct_reserve_share",
    "food_insecurity_rate", "mean_reserve_per_person",
    "mean_post_consumption_reserve_per_person", "sanction_events",
    "population", "households", "mean_age",
]


def config_for(base, factor=None, level=None):
    cfg = copy.deepcopy(base)
    if factor is None:
        return cfg
    if factor == "resource_abundance_multiplier":
        cfg.resource_abundance = base.resource_abundance * float(level)
    else:
        setattr(cfg, factor, float(level))
    return cfg


def seed_for(base_seed, run_index):
    # Same seed sequence for baseline and every treatment: common random numbers.
    return int(base_seed + run_index * 7919)


def run_condition(base, condition, factor, level, runs):
    cfg = config_for(base, factor, level)
    frames = []
    for i in range(runs):
        seed = seed_for(base.seed, i)
        frame = V2.run_one(cfg, seed)
        frame["condition"] = condition
        frame["factor"] = factor or "baseline"
        frame["parameter_value"] = 1.0 if factor is None else float(level)
        frame["run_index"] = i
        frame["configured_resource_abundance"] = cfg.resource_abundance
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def ci95(series):
    x = pd.Series(series).dropna().astype(float)
    n = len(x)
    if n < 2:
        return (float(x.mean()) if n else math.nan, math.nan, math.nan)
    mean = float(x.mean())
    se = float(x.std(ddof=1) / math.sqrt(n))
    # Normal approximation is adequate for a descriptive first pass; report n.
    return mean, mean - 1.96 * se, mean + 1.96 * se


def summarize(annual):
    # Run-level endpoint and time-averaged metrics; runs, not annual rows, are
    # the independent units for uncertainty calculations.
    run_rows = []
    for (condition, factor, value, run_index, seed), group in annual.groupby(
        ["condition", "factor", "parameter_value", "run_index", "run_seed"]
    ):
        row = {"condition": condition, "factor": factor,
               "parameter_value": value, "run_index": run_index,
               "run_seed": seed}
        for metric in METRICS:
            row[f"final_{metric}"] = float(group.sort_values("year")[metric].iloc[-1])
            row[f"time_mean_{metric}"] = float(group[metric].mean())
        run_rows.append(row)
    run_df = pd.DataFrame(run_rows)
    rows = []
    for (condition, factor, value), group in run_df.groupby(
        ["condition", "factor", "parameter_value"]
    ):
        row = {"condition": condition, "factor": factor, "parameter_value": value,
               "n_runs": len(group)}
        for metric in METRICS:
            for window in ("final", "time_mean"):
                name = f"{window}_{metric}"
                mean, low, high = ci95(group[name])
                row[f"{name}_mean"] = mean
                row[f"{name}_ci95_low"] = low
                row[f"{name}_ci95_high"] = high
                row[f"{name}_sd"] = float(group[name].std(ddof=1)) if len(group) > 1 else math.nan
        rows.append(row)
    return run_df, pd.DataFrame(rows)


def make_plots(summary, out):
    baseline = summary[summary.factor == "baseline"]
    for metric in ["household_reserve_gini", "top_10pct_reserve_share",
                   "food_insecurity_rate", "mean_reserve_per_person", "population"]:
        for factor, group in summary[summary.factor != "baseline"].groupby("factor"):
            group = group.sort_values("parameter_value")
            fig, ax = plt.subplots(figsize=(8, 5))
            ax.errorbar(group.parameter_value,
                        group[f"time_mean_{metric}_mean"],
                        yerr=[
                            group[f"time_mean_{metric}_mean"] - group[f"time_mean_{metric}_ci95_low"],
                            group[f"time_mean_{metric}_ci95_high"] - group[f"time_mean_{metric}_mean"],
                        ], marker="o", capsize=3, label=factor)
            if not baseline.empty:
                ax.axhline(float(baseline.iloc[0][f"time_mean_{metric}_mean"]),
                           linestyle="--", label="baseline")
            ax.set_xlabel("Parameter value (abundance uses baseline multiplier)")
            ax.set_ylabel(metric.replace("_", " "))
            ax.set_title(f"V2 sensitivity: {factor} → {metric.replace('_', ' ')}")
            ax.legend()
            fig.tight_layout()
            fig.savefig(out / f"sensitivity_{factor}_{metric}.png", dpi=160)
            plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--years", type=int, default=100)
    parser.add_argument("--population", type=int, default=200)
    parser.add_argument("--seed", type=int, default=20261120)
    parser.add_argument("--factors", nargs="*", default=list(FACTORS), choices=list(FACTORS))
    parser.add_argument("--output", default="v2_sensitivity_results")
    args = parser.parse_args()
    if args.runs < 2 or args.years < 1 or args.population < 1:
        parser.error("runs must be >=2, years and population must be >=1")

    base = V2.Config(runs=args.runs, years=args.years, population=args.population,
                     target_population=args.population, seed=args.seed)
    base.households = max(10, min(40, args.population // 5))
    base.camps = max(2, min(10, base.households // 2))
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    model_hash = hashlib.sha256(MODEL_FILE.read_bytes()).hexdigest()
    manifest = {
        "project": "Social Dynamics Simulation",
        "study": "V2 one-factor-at-a-time parameter sensitivity",
        "model_file": MODEL_FILE.name,
        "model_sha256": model_hash,
        "python": sys.version,
        "platform": platform.platform(),
        "runs_per_condition": args.runs,
        "years": args.years,
        "base_seed": args.seed,
        "seed_rule": "base_seed + run_index * 7919; common random numbers across conditions",
        "baseline_config": vars(base),
        "factor_levels": {k: FACTORS[k] for k in args.factors},
        "metrics": METRICS,
        "notes": [
            "V2 source is imported, not modified.",
            "Resource abundance levels are multipliers of the baseline value.",
            "95% intervals use a normal approximation over independent run-level summaries.",
            "This first pass is one-factor-at-a-time; it does not estimate interactions or Sobol indices.",
            "Household reserve inequality is a proxy, not private wealth inequality.",
            "The V2 population regulator fixes population toward target_population and limits demographic inference."
        ]
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    frames = [run_condition(base, "baseline", None, None, args.runs)]
    for factor in args.factors:
        for level in FACTORS[factor]:
            # The 1.0 resource multiplier duplicates the baseline but is retained
            # as a treatment row for transparent plotting and paired comparison.
            condition = f"{factor}={level:g}"
            frames.append(run_condition(base, condition, factor, level, args.runs))
    annual = pd.concat(frames, ignore_index=True)
    annual.to_csv(out / "annual_run_results.csv", index=False)
    run_df, summary = summarize(annual)
    run_df.to_csv(out / "run_level_results.csv", index=False)
    summary.to_csv(out / "condition_summary.csv", index=False)
    make_plots(summary, out)

    # Paired differences versus baseline for the same run seeds.
    base_runs = run_df[run_df.factor == "baseline"].set_index("run_index")
    paired = []
    for _, row in run_df[run_df.factor != "baseline"].iterrows():
        b = base_runs.loc[row.run_index]
        rec = {"condition": row.condition, "factor": row.factor,
               "parameter_value": row.parameter_value, "run_index": row.run_index,
               "run_seed": row.run_seed}
        for metric in METRICS:
            key = f"time_mean_{metric}"
            rec[f"delta_{key}"] = float(row[key] - b[key])
        paired.append(rec)
    pd.DataFrame(paired).to_csv(out / "paired_differences_vs_baseline.csv", index=False)

    print(f"Completed {len(frames)} conditions; {len(annual)} annual run records.")
    print(f"Model SHA256: {model_hash}")
    print(f"Outputs: {out.resolve()}")
    print(summary[summary.factor == "baseline"][["condition", "n_runs",
          "time_mean_household_reserve_gini_mean", "time_mean_food_insecurity_rate_mean",
          "time_mean_population_mean"]].to_string(index=False))

if __name__ == "__main__":
    main()