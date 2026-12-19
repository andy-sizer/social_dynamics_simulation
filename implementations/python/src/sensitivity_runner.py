"""Reproducible multifactorial sensitivity experiments for Social Dynamics Simulation V2.0.4.

Uses a 27-run, three-level orthogonal array (OA(27, 13, 3, 2)). Every pair of
factors is fully crossed: each of the nine low/middle/high combinations occurs
equally often. With 12 factors this is a compact, balanced multifactorial
screening design that estimates main effects and permits pairwise interaction
inspection. It is not a substitute for confirmatory follow-up experiments.

Example quick test:
  python sensitivity_runner.py --runs 2 --years 3 --population 40 --output smoke

Full first-pass design:
  python sensitivity_runner.py --runs 30 --years 100 --output v2_0_4_factorial
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import itertools
import json
import math
import os
import tempfile
import traceback
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student_t
import matplotlib.pyplot as plt

from input_validation import require_integer, require_number, validate_config

MODEL_FILE = Path(__file__).with_name("social_dynamics.py")
SPEC = importlib.util.spec_from_file_location("v2_0_4_model", MODEL_FILE)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"Cannot load V2 model at {MODEL_FILE}")
V2 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = V2
SPEC.loader.exec_module(V2)

# Three design levels per factor: low, baseline/middle, high.
FACTORS = {
    "resource_abundance_multiplier": [0.75, 1.00, 1.25],
    "predictability": [0.25, 0.75, 1.00],
    "concentration": [0.00, 0.25, 0.50],
    "mobility": [0.00, 0.50, 1.00],
    "cooperation": [0.00, 0.75, 1.00],
    "sanction_strength": [0.00, 0.50, 1.00],
    "spoilage_rate": [0.00, 0.12, 0.24],
    "storage_capacity_per_adult": [2.5, 5.0, 7.5],
    "annual_mortality": [0.010, 0.025, 0.040],
    "annual_birth_probability": [0.015, 0.035, 0.055],
    "competitive_effort": [0.00, 0.15, 0.30],
    "skill_variation": [0.00, 0.12, 0.24],
}
LEVEL_NAMES = ["low", "middle", "high"]
METRICS = [
    "household_reserve_gini", "top_10pct_reserve_share", "food_insecurity_rate",
    "mean_reserve_per_person", "mean_post_consumption_reserve_per_person",
    "sanction_events", "population", "households", "mean_age",
    "overflow_stock", "overflow_added_cumulative", "overflow_spoiled_cumulative",
]


def projective_columns():
    """13 representatives of nonzero GF(3)^3 vectors modulo scalar multiples."""
    reps = []
    for v in itertools.product(range(3), repeat=3):
        if v == (0, 0, 0):
            continue
        first = next(x for x in v if x != 0)
        if first == 1:
            reps.append(v)
    assert len(reps) == 13
    return reps


def orthogonal_array(n_factors):
    """Return 27 rows with pairwise-orthogonal 3-level assignments."""
    n_factors = require_integer("n_factors", n_factors, minimum=1)
    if n_factors > 13:
        raise ValueError("The OA(27,13,3,2) supports between 1 and 13 factors")
    rows = list(itertools.product(range(3), repeat=3))
    cols = projective_columns()[:n_factors]
    design = np.array([[sum(a*b for a, b in zip(row, col)) % 3
                        for col in cols] for row in rows], dtype=int)
    # Relabel levels so the all-zero design row is the all-middle baseline.
    return (design + 1) % 3


def validate_design(design):
    """Validate the shape, levels and pairwise balance of an OA design."""
    array = np.asarray(design)
    if array.ndim != 2 or not 1 <= array.shape[1] <= 13 or array.shape[0] != 27:
        raise ValueError("design must be a 27-row matrix with 1 to 13 factors")
    if not np.issubdtype(array.dtype, np.integer) or np.any((array < 0) | (array > 2)):
        raise ValueError("design levels must be integers in {0, 1, 2}")
    n_rows, n_cols = array.shape
    for i in range(n_cols):
        for j in range(i + 1, n_cols):
            counts = np.zeros((3, 3), dtype=int)
            for a, b in array[:, [i, j]]:
                counts[a, b] += 1
            if not np.all(counts == n_rows // 9):
                raise AssertionError(f"Factors {i},{j} are not pairwise balanced: {counts}")
    return True


def _validate_factor_names(factors):
    if isinstance(factors, (str, bytes)):
        raise ValueError("factors must be a sequence of supported factor names")
    try:
        names = list(factors)
    except TypeError as exc:
        raise ValueError("factors must be a sequence of supported factor names") from exc
    if not names or any(not isinstance(name, str) or name not in FACTORS for name in names):
        raise ValueError("factors contains an unknown or empty factor selection")
    if len(set(names)) != len(names):
        raise ValueError("factors must not contain duplicates")
    return names


def config_for(base, factors, values):
    validate_config(base)
    names = _validate_factor_names(factors)
    try:
        levels = list(values)
    except TypeError as exc:
        raise ValueError("values must be a sequence matching factors") from exc
    if len(names) != len(levels):
        raise ValueError("factors and values must have equal lengths")
    cfg = copy.deepcopy(base)
    for factor, level in zip(names, levels):
        level = require_number(f"values[{factor}]", level, minimum=0.0)
        if not any(math.isclose(level, float(allowed), rel_tol=0.0, abs_tol=1e-12)
                   for allowed in FACTORS[factor]):
            raise ValueError(f"value {level} is not a declared level for factor {factor}")
        if factor == "resource_abundance_multiplier":
            cfg.resource_abundance = base.resource_abundance * float(level)
        else:
            setattr(cfg, factor, float(level))
    validate_config(cfg)
    return cfg


def seed_for(base_seed, run_index):
    base_seed = require_integer("base_seed", base_seed, minimum=0)
    run_index = require_integer("run_index", run_index, minimum=0)
    return base_seed + run_index * 7919


def run_design_condition(base, factors, design_row, design_id, runs):
    names = _validate_factor_names(factors)
    validate_config(base)
    try:
        row = list(design_row)
    except TypeError as exc:
        raise ValueError("design_row must match factors") from exc
    if len(row) != len(names):
        raise ValueError("design_row and factors must have equal lengths")
    levels = [require_integer(f"design_row[{i}]", level, minimum=0)
              for i, level in enumerate(row)]
    if any(level > 2 for level in levels):
        raise ValueError("design_row levels must be in {0, 1, 2}")
    if not isinstance(design_id, str) or not design_id.strip():
        raise ValueError("design_id must be a non-empty string")
    runs = require_integer("runs", runs, minimum=1)
    values = [FACTORS[f][level] for f, level in zip(names, levels)]
    cfg = config_for(base, names, values)
    frames = []
    for run_index in range(runs):
        seed = seed_for(base.seed, run_index)
        frame = V2.run_one(cfg, seed)
        frame["design_id"] = design_id
        frame["run_index"] = run_index
        frame["run_seed"] = seed
        for factor, value, level in zip(names, values, levels):
            frame[f"factor_{factor}"] = float(value)
            frame[f"level_{factor}"] = LEVEL_NAMES[int(level)]
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def ci95(series):
    try:
        x = pd.Series(series).dropna().astype(float)
    except (TypeError, ValueError) as exc:
        raise ValueError("series must contain numeric observations") from exc
    if not np.isfinite(x.to_numpy(dtype=float)).all():
        raise ValueError("series must contain only finite observations or NaN")
    n = len(x)
    if n < 2:
        return (float(x.mean()) if n else math.nan, math.nan, math.nan)
    mean = float(x.mean())
    se = float(x.std(ddof=1) / math.sqrt(n))
    return mean, mean - 1.96 * se, mean + 1.96 * se


def _validate_analysis_frame(frame, required_columns, label):
    if not isinstance(frame, pd.DataFrame):
        raise ValueError(f"{label} must be a pandas DataFrame")
    missing = sorted(set(required_columns) - set(frame.columns))
    if missing:
        raise ValueError(f"{label} is missing required columns: {missing}")
    if frame.empty:
        raise ValueError(f"{label} must not be empty")
    for column in required_columns:
        if column in ("design_id", "factor"):
            if not frame[column].map(lambda value: isinstance(value, str) and bool(value.strip())).all():
                raise ValueError(f"{label}.{column} must contain non-empty strings")
            continue
        try:
            numeric = pd.to_numeric(frame[column], errors="raise").to_numpy(dtype=float)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{label}.{column} must contain numeric values") from exc
        if not np.isfinite(numeric).all():
            raise ValueError(f"{label}.{column} must contain only finite values")
        if column in ("run_index", "run_seed", "year"):
            minimum = 1 if column == "year" else 0
            if np.any(numeric < minimum) or not np.equal(numeric, np.floor(numeric)).all():
                raise ValueError(f"{label}.{column} must contain integers >= {minimum}")
    return frame


def paired_block_contrasts(run_df, factors):
    """Estimate high-minus-low factor contrasts using common seed blocks.

    For each seed block, average outcomes over OA rows at each factor level,
    then calculate a paired high-minus-low difference. The independent units
    for uncertainty are seed blocks, not the individual OA rows.
    """
    factors = _validate_factor_names(factors)
    required = ["run_index"]
    for factor in factors:
        required.append(f"factor_{factor}")
        for metric in METRICS:
            required.extend((f"final_{metric}", f"time_mean_{metric}"))
    _validate_analysis_frame(run_df, required, "run_df")
    for factor in factors:
        values = pd.to_numeric(run_df[f"factor_{factor}"], errors="raise").to_numpy(dtype=float)
        if any(not np.isclose(value, allowed, rtol=0.0, atol=1e-12)
               for value in values for allowed in []):
            raise ValueError(f"run_df factor_{factor} contains unsupported values")
        if not all(any(math.isclose(value, float(allowed), rel_tol=0.0, abs_tol=1e-12)
                       for allowed in FACTORS[factor]) for value in values):
            raise ValueError(f"run_df factor_{factor} contains unsupported values")
    rows = []
    for factor in factors:
        col = f"factor_{factor}"
        for metric in METRICS:
            for window in ("final", "time_mean"):
                outcome = f"{window}_{metric}"
                block_level = run_df.groupby(["run_index", col], as_index=False)[outcome].mean()
                pivot = block_level.pivot(index="run_index", columns=col, values=outcome)
                low, high = float(FACTORS[factor][0]), float(FACTORS[factor][-1])
                if low not in pivot.columns or high not in pivot.columns:
                    continue
                paired = (pivot[high] - pivot[low]).dropna()
                n = int(paired.size)
                mean = float(paired.mean()) if n else math.nan
                sd = float(paired.std(ddof=1)) if n > 1 else math.nan
                se = sd / math.sqrt(n) if n > 1 else math.nan
                crit = float(student_t.ppf(0.975, n - 1)) if n > 1 else math.nan
                rows.append({
                    "factor": factor, "metric": metric, "window": window,
                    "contrast": "high_minus_low", "low_value": low,
                    "high_value": high, "independent_seed_blocks": n,
                    "paired_mean_difference": mean,
                    "paired_sd": sd, "paired_se": se,
                    "ci95_low": mean - crit * se if n > 1 else math.nan,
                    "ci95_high": mean + crit * se if n > 1 else math.nan,
                    "inference_unit": "common_random_number_seed_block",
                })
    return pd.DataFrame(rows)


def summarize(annual, factors):
    factors = _validate_factor_names(factors)
    factor_cols = [f"factor_{f}" for f in factors]
    required = ["design_id", "run_index", "run_seed", "year", *factor_cols, *METRICS]
    _validate_analysis_frame(annual, required, "annual")
    for factor in factors:
        values = pd.to_numeric(annual[f"factor_{factor}"], errors="raise").to_numpy(dtype=float)
        if not all(any(math.isclose(value, float(allowed), rel_tol=0.0, abs_tol=1e-12)
                       for allowed in FACTORS[factor]) for value in values):
            raise ValueError(f"annual factor_{factor} contains unsupported values")
    run_rows = []
    keys = ["design_id", "run_index", "run_seed"] + factor_cols
    for key, group in annual.groupby(keys, dropna=False):
        key = key if isinstance(key, tuple) else (key,)
        row = dict(zip(keys, key))
        for metric in METRICS:
            ordered = group.sort_values("year")
            row[f"final_{metric}"] = float(ordered[metric].iloc[-1])
            row[f"time_mean_{metric}"] = float(group[metric].mean())
        run_rows.append(row)
    run_df = pd.DataFrame(run_rows)

    # Main effects: marginal means at each factor level, averaging over all
    # other factors and design rows; independent units are replicate runs.
    main_rows = []
    for factor in factors:
        col = f"factor_{factor}"
        for value in FACTORS[factor]:
            subset = run_df[np.isclose(run_df[col], float(value))]
            rec = {"factor": factor, "parameter_value": value,
                   "level": LEVEL_NAMES[FACTORS[factor].index(value)],
                   "n_runs": len(subset)}
            for metric in METRICS:
                for window in ("final", "time_mean"):
                    mean, low, high = ci95(subset[f"{window}_{metric}"])
                    rec[f"{window}_{metric}_mean"] = mean
                    rec[f"{window}_{metric}_ci95_low"] = low
                    rec[f"{window}_{metric}_ci95_high"] = high
            main_rows.append(rec)

    # Pairwise interaction surfaces. Pre-aggregate each pair once; this avoids
    # thousands of repeated DataFrame scans in the full 12-factor design.
    interaction_rows = []
    time_mean_cols = [f"time_mean_{metric}" for metric in METRICS]
    for i, f1 in enumerate(factors):
        for f2 in factors[i+1:]:
            c1, c2 = f"factor_{f1}", f"factor_{f2}"
            pair_means = run_df.groupby([c1, c2], sort=False)[time_mean_cols].mean()
            pair_counts = run_df.groupby([c1, c2], sort=False).size()
            marginal_1 = run_df.groupby(c1, sort=False)[time_mean_cols].mean()
            marginal_2 = run_df.groupby(c2, sort=False)[time_mean_cols].mean()
            for v1 in FACTORS[f1]:
                for v2 in FACTORS[f2]:
                    key = (float(v1), float(v2))
                    rec = {"factor_1": f1, "value_1": v1,
                           "factor_2": f2, "value_2": v2,
                           "n_runs": int(pair_counts.get(key, 0))}
                    for metric in METRICS:
                        outcome = f"time_mean_{metric}"
                        cell_mean = float(pair_means.loc[key, outcome]) if key in pair_means.index else math.nan
                        marginal_1_mean = float(marginal_1.loc[float(v1), outcome])
                        marginal_2_mean = float(marginal_2.loc[float(v2), outcome])
                        grand_mean = float(run_df[outcome].mean())
                        rec[outcome] = cell_mean
                        rec[f"interaction_deviation_{metric}"] = (
                            cell_mean - marginal_1_mean - marginal_2_mean + grand_mean
                        ) if math.isfinite(cell_mean) else math.nan
                    interaction_rows.append(rec)
    interactions_df = pd.DataFrame(interaction_rows)
    interactions_df["interpretation"] = "exploratory_screening_only_aliasing_not_resolved"
    contrasts = paired_block_contrasts(run_df, factors)
    return run_df, pd.DataFrame(main_rows), interactions_df, contrasts


def make_plots(main_effects, out):
    required = ["factor", "parameter_value"] + [
        f"time_mean_{metric}_mean" for metric in [
            "household_reserve_gini", "top_10pct_reserve_share",
            "food_insecurity_rate", "mean_reserve_per_person",
            "population", "overflow_stock"
        ]
    ]
    _validate_analysis_frame(main_effects, required, "main_effects")
    for factor in main_effects["factor"].unique():
        if factor not in FACTORS:
            raise ValueError(f"main_effects contains unsupported factor {factor}")
        values = pd.to_numeric(
            main_effects.loc[main_effects["factor"] == factor, "parameter_value"],
            errors="raise"
        ).to_numpy(dtype=float)
        if not all(any(math.isclose(value, float(allowed), rel_tol=0.0, abs_tol=1e-12)
                       for allowed in FACTORS[factor]) for value in values):
            raise ValueError(f"main_effects contains unsupported levels for {factor}")
    if not isinstance(out, (str, os.PathLike)) or not str(out).strip():
        raise ValueError("out must be a non-empty output directory")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for metric in ["household_reserve_gini", "top_10pct_reserve_share",
                   "food_insecurity_rate", "mean_reserve_per_person",
                   "population", "overflow_stock"]:
        for factor, group in main_effects.groupby("factor"):
            group = group.sort_values("parameter_value")
            fig, ax = plt.subplots(figsize=(7, 4.5))
            ax.plot(group.parameter_value, group[f"time_mean_{metric}_mean"], marker="o")
            ax.set_xlabel(factor + " (low / middle / high)")
            ax.set_ylabel("Marginal mean: " + metric.replace("_", " "))
            ax.set_title(f"V2.0.4 multifactorial main effect: {factor}")
            fig.tight_layout()
            fig.savefig(out / f"main_effect_{factor}_{metric}.png", dpi=140)
            plt.close(fig)


def _canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _atomic_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True, allow_nan=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def _checkpoint_path(checkpoint_dir, design_index, run_index):
    return Path(checkpoint_dir) / f"OA{design_index:02d}_run{run_index:04d}.json"


def _save_checkpoint(path, frame, fingerprint, design_id, run_index, seed):
    records = frame.to_dict(orient="records")
    payload_digest = hashlib.sha256(_canonical_json(records).encode("utf-8")).hexdigest()
    checkpoint = {
        "format_version": 1,
        "study_fingerprint": fingerprint,
        "design_id": design_id,
        "run_index": run_index,
        "run_seed": seed,
        "row_count": len(records),
        "columns": list(frame.columns),
        "payload_sha256": payload_digest,
        "records": records,
    }
    _atomic_json(path, checkpoint)


def _load_checkpoint(path, fingerprint, design_id, run_index, seed, years):
    with Path(path).open("r", encoding="utf-8") as handle:
        checkpoint = json.load(handle)
    if not isinstance(checkpoint, dict):
        raise ValueError(f"Checkpoint integrity failure in {path}: checkpoint must be an object")
    expected = {
        "format_version": 1,
        "study_fingerprint": fingerprint,
        "design_id": design_id,
        "run_index": run_index,
        "run_seed": seed,
    }
    for key, value in expected.items():
        if checkpoint.get(key) != value:
            raise ValueError(f"Checkpoint integrity failure in {path}: {key} mismatch")
    records = checkpoint.get("records")
    if not isinstance(records, list) or len(records) != years or checkpoint.get("row_count") != years:
        raise ValueError(f"Checkpoint integrity failure in {path}: expected {years} annual rows")
    if not all(isinstance(record, dict) for record in records):
        raise ValueError(f"Checkpoint integrity failure in {path}: records must be objects")
    digest = hashlib.sha256(_canonical_json(records).encode("utf-8")).hexdigest()
    if digest != checkpoint.get("payload_sha256"):
        raise ValueError(f"Checkpoint integrity failure in {path}: payload hash mismatch")
    columns = checkpoint.get("columns")
    if (not isinstance(columns, list) or not columns or
            not all(isinstance(column, str) for column in columns) or
            len(columns) != len(set(columns)) or
            any(set(record) != set(columns) for record in records)):
        raise ValueError(f"Checkpoint integrity failure in {path}: column schema mismatch")
    frame = pd.DataFrame.from_records(records, columns=columns)
    if "year" not in frame or frame.empty:
        raise ValueError(f"Checkpoint integrity failure in {path}: annual year field is missing")
    years_found = pd.to_numeric(frame["year"], errors="coerce").to_numpy()
    if (not np.isfinite(years_found).all() or
            not np.equal(years_found, np.floor(years_found)).all() or
            not np.array_equal(np.sort(years_found.astype(int)), np.arange(1, years + 1))):
        raise ValueError(f"Checkpoint integrity failure in {path}: annual years are incomplete")
    numeric = frame.select_dtypes(include=[np.number]).to_numpy(dtype=float)
    if not np.isfinite(numeric).all():
        raise ValueError(f"Checkpoint integrity failure in {path}: non-finite numeric data")
    return frame


def _write_outputs(annual, factors, out):
    if annual.empty:
        return
    annual.to_csv(out / "annual_run_results.csv", index=False)
    run_df, main_effects, interactions, paired_contrasts = summarize(annual, factors)
    run_df.to_csv(out / "run_level_results.csv", index=False)
    main_effects.to_csv(out / "main_effects.csv", index=False)
    interactions.to_csv(out / "pairwise_interactions.csv", index=False)
    paired_contrasts.to_csv(out / "paired_block_contrasts.csv", index=False)
    make_plots(main_effects, out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=30, help="Replicate simulations per design row")
    parser.add_argument("--years", type=int, default=100)
    parser.add_argument("--population", type=int, default=200)
    parser.add_argument("--seed", type=int, default=20261120)
    parser.add_argument("--factors", nargs="*", default=list(FACTORS), choices=list(FACTORS))
    parser.add_argument("--output", default="v2_0_4_factorial_results")
    parser.add_argument("--resume", action="store_true", help="Resume an existing compatible study from verified checkpoints")
    args = parser.parse_args()
    if args.runs < 2 or args.years < 1 or args.population < 1 or args.seed < 0:
        parser.error("runs must be >=2, years and population must be >=1, and seed must be >=0")
    if not args.factors or len(args.factors) > 13 or len(set(args.factors)) != len(args.factors):
        parser.error("select between 1 and 13 unique factors")
    if not isinstance(args.output, str) or not args.output.strip():
        parser.error("output must be a non-empty directory path")
    households = min(args.population, max(1, min(40, args.population // 5)))
    camps = min(households, max(1, min(10, households // 2)))

    base = V2.Config(runs=args.runs, years=args.years, population=args.population,
                     households=households, camps=camps,
                     target_population=args.population, seed=args.seed)
    design = orthogonal_array(len(args.factors))
    validate_design(design)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    checkpoint_dir = out / "checkpoints"
    checkpoint_dir.mkdir(exist_ok=True)
    model_hash = hashlib.sha256(MODEL_FILE.read_bytes()).hexdigest()
    runner_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    study_spec = {
        "project": "Social Dynamics Simulation",
        "version": "2.0.4",
        "design": "OA(27,13,3,2), first selected columns; paired seed-block inference",
        "model_sha256": model_hash,
        "runner_sha256": runner_hash,
        "runs_per_design_row": args.runs,
        "design_rows": len(design),
        "years": args.years,
        "population": args.population,
        "base_seed": args.seed,
        "seed_rule": "base_seed + run_index * 7919; common random numbers across design rows",
        "baseline_config": vars(base),
        "factors": args.factors,
        "factor_levels": {f: FACTORS[f] for f in args.factors},
        "design_matrix": design.tolist(),
    }
    fingerprint = hashlib.sha256(_canonical_json(study_spec).encode("utf-8")).hexdigest()
    manifest_path = out / "manifest.json"
    if args.resume:
        if not manifest_path.exists():
            parser.error("--resume requires an existing manifest.json in the output directory")
        try:
            with manifest_path.open("r", encoding="utf-8") as handle:
                old_manifest = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            parser.error(f"Cannot resume: manifest.json is unreadable or invalid JSON ({exc})")
        if not isinstance(old_manifest, dict):
            parser.error("Cannot resume: manifest must contain a JSON object")
        if old_manifest.get("study_fingerprint") != fingerprint:
            parser.error("Cannot resume: model, runner, or experiment settings differ from the saved study")
    elif manifest_path.exists():
        parser.error("Output directory already contains a study; use --resume or choose a new --output directory")

    manifest = {
        **study_spec,
        "study_fingerprint": fingerprint,
        "status": "running",
        "started_or_resumed_at_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "checkpoint_format": "one atomic JSON checkpoint per design-row/replicate, with payload SHA-256",
        "completed_simulations": 0,
        "failed_simulations_current": 0,
        "expected_simulations": len(design) * args.runs,
        "design_validation": "Every pair of factors contains all nine level combinations equally often (3 times).",
        "statistical_scope": [
            "This OA is a screening design; pairwise interaction surfaces are exploratory diagnostics.",
            "The OA does not independently identify all 66 pairwise interactions in the 12-factor study.",
            "Paired high-minus-low main-effect contrasts use replicate index as the common-random-number seed block.",
            "Uncertainty is estimated across independent seed blocks with Student-t intervals; OA rows within a block are averaged before contrasts.",
            "Pairwise interaction surfaces remain exploratory because the screening design does not resolve interaction aliasing.",
            "Confirmatory 3x3 interaction experiments across multiple backgrounds are a required follow-up stage."
        ],
    }
    if args.resume:
        manifest["original_started_at_utc"] = old_manifest.get("original_started_at_utc", old_manifest.get("started_or_resumed_at_utc"))
        manifest["resume_count"] = int(old_manifest.get("resume_count", 0)) + 1
    else:
        manifest["original_started_at_utc"] = manifest["started_or_resumed_at_utc"]
        manifest["resume_count"] = 0
    failures_path = out / "failures.json"
    if args.resume and failures_path.exists():
        try:
            failures = json.loads(failures_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            parser.error(f"Cannot resume: failures.json is unreadable or invalid JSON ({exc})")
        if not isinstance(failures, list) or not all(isinstance(item, dict) for item in failures):
            parser.error("Cannot resume: failures.json must contain a list of failure records")
    else:
        failures = []
    _atomic_json(manifest_path, manifest)

    completed_frames = []
    current_failures = []
    completed = 0
    try:
        for design_index, design_row in enumerate(design):
            design_id = f"OA{design_index:02d}"
            factor_values = [FACTORS[f][int(level)] for f, level in zip(args.factors, design_row)]
            cfg = config_for(base, args.factors, factor_values)
            for run_index in range(args.runs):
                seed = seed_for(base.seed, run_index)
                checkpoint = _checkpoint_path(checkpoint_dir, design_index, run_index)
                if checkpoint.exists():
                    frame = _load_checkpoint(checkpoint, fingerprint, design_id, run_index, seed, args.years)
                    completed_frames.append(frame)
                    completed += 1
                    continue
                try:
                    frame = V2.run_one(cfg, seed)
                    frame["design_id"] = design_id
                    frame["run_index"] = run_index
                    frame["run_seed"] = seed
                    for factor, value, level in zip(args.factors, factor_values, design_row):
                        frame[f"factor_{factor}"] = float(value)
                        frame[f"level_{factor}"] = LEVEL_NAMES[int(level)]
                    if len(frame) != args.years:
                        raise RuntimeError(f"Model returned {len(frame)} rows; expected {args.years}")
                    _save_checkpoint(checkpoint, frame, fingerprint, design_id, run_index, seed)
                    completed_frames.append(frame)
                    completed += 1
                except Exception as exc:
                    record = {
                        "design_id": design_id, "design_index": design_index,
                        "run_index": run_index, "run_seed": seed,
                        "error_type": type(exc).__name__, "error": str(exc),
                        "traceback": traceback.format_exc(),
                    }
                    failures.append(record)
                    current_failures.append(record)
                    _atomic_json(failures_path, failures)
                manifest["completed_simulations"] = completed
                manifest["failed_simulations_current"] = len(current_failures)
                manifest["status"] = "running"
                _atomic_json(manifest_path, manifest)
    except KeyboardInterrupt:
        manifest["status"] = "interrupted"
        manifest["completed_simulations"] = completed
        manifest["failed_simulations_current"] = len(current_failures)
        _atomic_json(manifest_path, manifest)
        print("Interrupted. Completed runs are checkpointed; resume with the same command plus --resume.")
        raise SystemExit(130)

    # Re-read and verify every checkpoint before rebuilding aggregate outputs.
    verified_frames = []
    for design_index, design_row in enumerate(design):
        design_id = f"OA{design_index:02d}"
        for run_index in range(args.runs):
            checkpoint = _checkpoint_path(checkpoint_dir, design_index, run_index)
            if checkpoint.exists():
                verified_frames.append(_load_checkpoint(
                    checkpoint, fingerprint, design_id, run_index,
                    seed_for(base.seed, run_index), args.years))
    annual = pd.concat(verified_frames, ignore_index=True) if verified_frames else pd.DataFrame()
    _write_outputs(annual, args.factors, out)
    complete_count = len(verified_frames)
    manifest["completed_simulations"] = complete_count
    manifest["failed_simulations_current"] = len(current_failures)
    manifest["status"] = "complete" if complete_count == manifest["expected_simulations"] else "incomplete"
    manifest["missing_simulations"] = manifest["expected_simulations"] - complete_count
    manifest["failure_history_count"] = len(failures)
    manifest["annual_rows_written"] = len(annual)
    manifest["finished_at_utc"] = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()
    _atomic_json(manifest_path, manifest)
    _atomic_json(failures_path, failures)

    print(f"Study status: {manifest['status']}")
    print(f"Completed {complete_count}/{manifest['expected_simulations']} simulations; {manifest['missing_simulations']} missing.")
    print(f"Pairwise orthogonality: {validate_design(design)}")
    print(f"Model SHA256: {model_hash}")
    print(f"Runner SHA256: {runner_hash}")
    print(f"Outputs: {out.resolve()}")
    if not annual.empty:
        run_df, main_effects, _, paired_contrasts = summarize(annual, args.factors)
        print("Paired-block contrasts use independent seed blocks:")
        print(paired_contrasts[paired_contrasts.factor == args.factors[0]][
            ["factor", "metric", "window", "independent_seed_blocks", "paired_mean_difference", "ci95_low", "ci95_high"]].head(6).to_string(index=False))
        print(main_effects[main_effects.factor == args.factors[0]][
            ["factor", "parameter_value", "n_runs", "time_mean_population_mean"]].to_string(index=False))
    if manifest["status"] != "complete":
        print("Some simulations failed or remain missing. Inspect failures.json; rerun with --resume after correcting the cause.")
        raise SystemExit(2)

if __name__ == "__main__":
    main()
