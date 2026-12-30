"""Replicated V2.0.6 long-horizon reserve/demography study.

Compares three fixed population-regulator targets while keeping initial
population, ecological/social parameters, and seed blocks constant. This is a
diagnostic sensitivity study of the existing regulator, not a mechanism change.

Default workload: 30 seed blocks x 3 regulator targets x 1,000 years.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student_t

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "implementations" / "python" / "src"))
import social_dynamics_simulation.legacy.v2.social_dynamics as model  # noqa: E402

TARGETS = (150, 200, 250)
TRAJECTORY_METRICS = (
    "population",
    "households",
    "household_reserve_gini",
    "person_reserve_gini",
    "household_total_reserve_gini",
    "top_10pct_reserve_share",
    "person_top_10pct_reserve_share",
    "household_total_top_10pct_reserve_share",
    "population_weighted_mean_reserve_per_person",
    "food_insecurity_rate",
    "overflow_stock",
    "demographic_natural_births",
    "demographic_natural_deaths",
    "demographic_regulator_additions",
    "demographic_regulator_removals",
    "demographic_regulator_net_change",
    "demographic_household_extinctions_natural",
    "demographic_regulator_households_created",
    "demographic_household_extinctions_regulator",
)
FLOW_METRICS = (
    "demographic_natural_births",
    "demographic_natural_deaths",
    "demographic_regulator_additions",
    "demographic_regulator_removals",
    "demographic_household_extinctions_natural",
    "demographic_regulator_households_created",
    "demographic_household_extinctions_regulator",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_trajectory(frame: pd.DataFrame, years: int, seed: int) -> None:
    if len(frame) != years:
        raise RuntimeError(
            f"seed {seed}: expected {years} annual rows, got {len(frame)}"
        )
    required = set(TRAJECTORY_METRICS) | {
        "year",
        "demographic_population_before",
        "demographic_population_after_natural",
        "demographic_population_after",
        "demographic_households_before",
        "demographic_households_after_natural",
        "demographic_households_after",
    }
    missing = required.difference(frame.columns)
    if missing:
        raise RuntimeError(f"seed {seed}: missing diagnostic columns {sorted(missing)}")
    if frame[list(required)].isna().any().any():
        raise RuntimeError(f"seed {seed}: missing values in required trajectory fields")
    if not np.array_equal(frame["year"].to_numpy(), np.arange(1, years + 1)):
        raise RuntimeError(
            f"seed {seed}: annual year sequence is incomplete or unordered"
        )

    natural_expected = (
        frame["demographic_population_before"]
        + frame["demographic_natural_births"]
        - frame["demographic_natural_deaths"]
    )
    if not np.array_equal(
        natural_expected.to_numpy(),
        frame["demographic_population_after_natural"].to_numpy(),
    ):
        raise RuntimeError(
            f"seed {seed}: natural population accounting identity failed"
        )

    final_expected = (
        frame["demographic_population_after_natural"]
        + frame["demographic_regulator_additions"]
        - frame["demographic_regulator_removals"]
    )
    if not np.array_equal(
        final_expected.to_numpy(),
        frame["demographic_population_after"].to_numpy(),
    ):
        raise RuntimeError(
            f"seed {seed}: regulator population accounting identity failed"
        )

    household_natural_expected = (
        frame["demographic_households_before"]
        - frame["demographic_household_extinctions_natural"]
    )
    if not np.array_equal(
        household_natural_expected.to_numpy(),
        frame["demographic_households_after_natural"].to_numpy(),
    ):
        raise RuntimeError(f"seed {seed}: natural household accounting identity failed")

    household_final_expected = (
        frame["demographic_households_after_natural"]
        + frame["demographic_regulator_households_created"]
        - frame["demographic_household_extinctions_regulator"]
    )
    if not np.array_equal(
        household_final_expected.to_numpy(),
        frame["demographic_households_after"].to_numpy(),
    ):
        raise RuntimeError(
            f"seed {seed}: regulator household accounting identity failed"
        )

    if years > 1:
        for before, after in (
            ("demographic_population_before", "demographic_population_after"),
            ("demographic_households_before", "demographic_households_after"),
        ):
            if not np.array_equal(
                frame[before].to_numpy()[1:], frame[after].to_numpy()[:-1]
            ):
                raise RuntimeError(
                    f"seed {seed}: transition continuity failed for {before}"
                )


def confidence_summary(values: pd.Series) -> dict[str, float | int]:
    x = pd.to_numeric(values, errors="raise").to_numpy(dtype=float)
    n = int(x.size)
    mean = float(np.mean(x))
    sd = float(np.std(x, ddof=1)) if n > 1 else 0.0
    se = sd / np.sqrt(n) if n > 1 else 0.0
    critical = float(student_t.ppf(0.975, n - 1)) if n > 1 else 0.0
    return {
        "n_seed_blocks": n,
        "mean": mean,
        "sd": sd,
        "ci95_low": mean - critical * se,
        "ci95_high": mean + critical * se,
        "q05": float(np.quantile(x, 0.05)),
        "median": float(np.quantile(x, 0.50)),
        "q95": float(np.quantile(x, 0.95)),
    }


def build_run_summaries(
    annual: pd.DataFrame, years: int
) -> tuple[pd.DataFrame, pd.DataFrame]:
    windows = (
        ("early_1_100", 1, min(100, years)),
        ("middle_101_500", min(101, years), min(500, years)),
        ("late_501_1000", min(501, years), years),
        ("whole_run", 1, years),
    )
    records = []
    for (target, seed), group in annual.groupby(
        ["regulator_target", "run_seed"], sort=True
    ):
        ordered = group.sort_values("year")
        for name, start, end in windows:
            if start > end:
                continue
            part = ordered[ordered["year"].between(start, end)]
            rec = {
                "regulator_target": int(target),
                "run_seed": int(seed),
                "window": name,
                "first_year": int(start),
                "last_year": int(end),
                "population_start": int(part["population"].iloc[0]),
                "population_end": int(part["demographic_population_after"].iloc[-1]),
                "households_start": int(part["households"].iloc[0]),
                "households_end": int(part["demographic_households_after"].iloc[-1]),
            }
            for metric in (
                "household_reserve_gini",
                "person_reserve_gini",
                "household_total_reserve_gini",
                "top_10pct_reserve_share",
                "person_top_10pct_reserve_share",
                "household_total_top_10pct_reserve_share",
                "population_weighted_mean_reserve_per_person",
                "food_insecurity_rate",
                "overflow_stock",
                "households",
            ):
                rec[f"mean_{metric}"] = float(part[metric].mean())
                rec[f"final_{metric}"] = float(part[metric].iloc[-1])
            for metric in FLOW_METRICS:
                rec[f"total_{metric}"] = int(part[metric].sum())
            rec["total_natural_net_population_change"] = (
                rec["total_demographic_natural_births"]
                - rec["total_demographic_natural_deaths"]
            )
            rec["total_regulator_net_population_change"] = (
                rec["total_demographic_regulator_additions"]
                - rec["total_demographic_regulator_removals"]
            )
            records.append(rec)

    run_windows = pd.DataFrame(records)
    summary_rows = []
    measure_cols = [
        col
        for col in run_windows.columns
        if col.startswith(("mean_", "final_", "total_"))
        or col in ("population_end", "households_end")
    ]
    for (target, window), group in run_windows.groupby(
        ["regulator_target", "window"], sort=True
    ):
        for metric in measure_cols:
            stats = confidence_summary(group[metric])
            summary_rows.append(
                {
                    "regulator_target": int(target),
                    "window": window,
                    "metric": metric,
                    **stats,
                }
            )
    return run_windows, pd.DataFrame(summary_rows)


def make_trajectory_summary(annual: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (target, year), group in annual.groupby(
        ["regulator_target", "year"], sort=True
    ):
        for metric in TRAJECTORY_METRICS:
            rows.append(
                {
                    "regulator_target": int(target),
                    "year": int(year),
                    "metric": metric,
                    **confidence_summary(group[metric]),
                }
            )
    return pd.DataFrame(rows)


def make_correlations(run_windows: pd.DataFrame) -> pd.DataFrame:
    rows = []
    late = run_windows[run_windows["window"] == "late_501_1000"]
    for target, group in late.groupby("regulator_target"):
        pairs = (
            ("mean_households", "mean_household_reserve_gini"),
            ("mean_households", "mean_person_reserve_gini"),
            ("mean_households", "mean_household_total_reserve_gini"),
            ("mean_households", "mean_top_10pct_reserve_share"),
            ("mean_households", "mean_person_top_10pct_reserve_share"),
        )
        for left, right in pairs:
            rows.append(
                {
                    "regulator_target": int(target),
                    "period": "late_501_1000",
                    "variable_1": left,
                    "variable_2": right,
                    "pearson_r": float(group[left].corr(group[right])),
                    "n_seed_blocks": int(group[[left, right]].dropna().shape[0]),
                    "interpretation": "descriptive_between_seed_association_not_causal",
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--years", type=int, default=1000)
    parser.add_argument("--population", type=int, default=200)
    parser.add_argument("--seed", type=int, default=20261220)
    parser.add_argument(
        "--output", type=Path, default=Path("v2_0_6_long_horizon_study")
    )
    args = parser.parse_args()
    if args.runs < 2 or args.years < 1 or args.population < 40 or args.seed < 0:
        parser.error(
            "runs >= 2, years >= 1, population >= 40, and seed >= 0 are required"
        )
    if not isinstance(args.output, Path) or not str(args.output).strip():
        parser.error("output must be a non-empty path")
    if args.years < 1000:
        windows = ("early_1_100", "middle_101_500", "late_501_1000", "whole_run")
        if args.years < 501:
            windows = ("early_1_100", "middle_101_500", "whole_run")
        if args.years < 101:
            windows = ("whole_run",)
        del windows  # window selection is handled by build_run_summaries.

    args.output.mkdir(parents=True, exist_ok=True)
    annual_frames = []
    households = min(40, args.population // 5)
    camps = min(10, max(1, households // 2))

    for target in TARGETS:
        for run_index in range(args.runs):
            seed = args.seed + run_index * 7919
            cfg = model.Config(
                population=args.population,
                households=households,
                camps=camps,
                years=args.years,
                runs=1,
                target_population=target,
                seed=args.seed,
            )
            frame = model.run_one(cfg, seed)
            validate_trajectory(frame, args.years, seed)
            frame.insert(0, "regulator_target", target)
            frame.insert(1, "run_index", run_index)
            annual_frames.append(frame)
            print(
                f"completed target={target} run={run_index + 1}/{args.runs} "
                f"seed={seed}",
                flush=True,
            )

    annual = pd.concat(annual_frames, ignore_index=True)
    annual_path = args.output / "annual_trajectories.csv.gz"
    annual.to_csv(annual_path, index=False, compression="gzip")
    run_windows, window_summary = build_run_summaries(annual, args.years)
    trajectory_summary = make_trajectory_summary(annual)
    correlations = make_correlations(run_windows)
    run_windows.to_csv(args.output / "run_window_summaries.csv", index=False)
    window_summary.to_csv(args.output / "window_summary_ci95.csv", index=False)
    trajectory_summary.to_csv(args.output / "annual_trajectory_ci95.csv", index=False)
    correlations.to_csv(args.output / "late_period_correlations.csv", index=False)

    model_path = (
        ROOT
        / "implementations"
        / "python"
        / "src"
        / "social_dynamics_simulation"
        / "legacy"
        / "v2"
        / "social_dynamics.py"
    )
    manifest = {
        "study": "V2.0.6 replicated reserve and demographic transition study",
        "status": "complete",
        "runs_per_treatment": args.runs,
        "years": args.years,
        "initial_population": args.population,
        "regulator_targets": list(TARGETS),
        "independent_seed_block_rule": "base_seed + run_index * 7919",
        "base_seed": args.seed,
        "common_seed_blocks_across_treatments": True,
        "warning": (
            "The same starting seeds are paired across regulator targets, but "
            "diverging population paths can consume random numbers differently; "
            "later random draws are not guaranteed to remain coupled."
        ),
        "mechanism_changes": False,
        "diagnostic_accounting_checks": "passed for every annual transition",
        "model_sha256": sha256(model_path),
        "runner_sha256": sha256(Path(__file__)),
        "git_commit": os.environ.get("GITHUB_SHA", "local"),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "outputs": [
            annual_path.name,
            "run_window_summaries.csv",
            "window_summary_ci95.csv",
            "annual_trajectory_ci95.csv",
            "late_period_correlations.csv",
        ],
    }
    (args.output / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    late = window_summary[window_summary["window"] == "late_501_1000"]
    report_lines = [
        "# V2.0.6 long-horizon reserve and demographic study",
        "",
        f"- Runs per regulator target: {args.runs}",
        f"- Simulated years per run: {args.years}",
        f"- Initial population: {args.population}",
        f"- Regulator targets: {', '.join(map(str, TARGETS))}",
        "- Model mechanisms changed: no",
        "- All annual population and household accounting checks: passed",
        "",
        "## Late-period (years 501–1000) treatment summaries",
        "",
        "Means and 95% confidence intervals are across independent seed blocks.",
        "",
        "| Target | Measure | Mean | 95% CI |",
        "|---:|---|---:|---:|",
    ]
    display_metrics = (
        "mean_household_reserve_gini",
        "mean_person_reserve_gini",
        "mean_household_total_reserve_gini",
        "mean_top_10pct_reserve_share",
        "mean_households",
        "total_demographic_natural_births",
        "total_demographic_natural_deaths",
        "total_demographic_regulator_additions",
        "total_demographic_regulator_removals",
    )
    for target in TARGETS:
        for metric in display_metrics:
            row = late[
                (late["regulator_target"] == target) & (late["metric"] == metric)
            ]
            if not row.empty:
                value = row.iloc[0]
                report_lines.append(
                    f"| {target} | {metric} | {value['mean']:.4f} | "
                    f"[{value['ci95_low']:.4f}, {value['ci95_high']:.4f}] |"
                )
    report_lines.extend(
        [
            "",
            "## Interpretation safeguards",
            "",
            "- Regulator target comparisons are sensitivity experiments, not a natural/no-regulator counterfactual.",
            "- Annual economic and reserve metrics are measured before that year's demographic transition.",
            "- Demographic flow fields describe the transition immediately after those annual observations.",
            "- Correlations between household counts and reserve inequality are descriptive, not causal.",
            "- Seed pairing is by initial seed only; trajectories may desynchronise in random-number consumption.",
            "- No scientific mechanism change is proposed by these measurements.",
        ]
    )
    (args.output / "study_report.md").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
