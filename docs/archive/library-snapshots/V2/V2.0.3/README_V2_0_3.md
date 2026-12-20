# Archived Library snapshot: README_V2_0_3.md

**Original Library path:** `/social dynamics/V2/V2.0.3/README_V2_0_3.md`  
**Status:** Historical snapshot. Current Git release records and controlled documents take precedence.  
**Preservation note:** Source body is retained; any former project title has been normalised to the current project name in accordance with the project naming decision.

---

# Social Dynamics Simulation — V2.0.3

**Status:** verified source release  
**Base:** uploaded V2.0.2 source package  
**Scope:** reliability and experiment-runner release; no new social mechanism is introduced.

## 1. What this release does

V2.0.3 carries forward the V2.0.2 model and its explicit perishable overflow accounting, and makes multifactorial sensitivity studies restartable and auditable.

- Preserves the V2.0.2 simulation mechanisms and parameterisation.
- Removes the obsolete “Social Dynamics Simulation” project framing from the model source and documentation. This is a framing correction, not a change to the model's substantive mechanisms.
- Preserves the explicit prohibition on private land ownership and wealth inheritance.
- Preserves the three-level, 27-row orthogonal-array screening design, the 12 default factors, and common random-number seed assignment across design rows.
- Adds atomic per-replicate checkpoints, per-run failure records, continuation after a failed replicate, explicit incomplete-study status, verified resume, and rebuilding of aggregate outputs from checkpoints.

V1, V2.0.1 and V2.0.2 source packages are not modified by this release.

## 2. Overflow accounting

Harvest exceeding household storage capacity is recorded in `Population.overflow_stock`. This stock is inaccessible to households and decays each season at `spoilage_rate`.

Reported annual quantities:

- `overflow_stock`: remaining overflow stock at the end of the year;
- `overflow_added_cumulative`: cumulative overflow ever added;
- `overflow_spoiled_cumulative`: cumulative overflow spoiled.

The accounting identity is:

`overflow_added_cumulative = overflow_stock + overflow_spoiled_cumulative`

With no new overflow inflow, `overflow_stock` declines as spoilage is applied. In a full simulation its annual end-point can rise in a year when new overflow additions exceed spoilage. It is therefore a decaying stock with continuing inflows, not a variable that is mathematically guaranteed to decline monotonically from one year-end observation to the next. The regression tests check the decay process and the cumulative accounting identity.

## 3. Multifactorial sensitivity runner

The default runner uses an OA(27,13,3,2) three-level orthogonal array and 12 model factors. It creates 27 design rows. Every pair of selected factors has all nine level combinations equally represented in the design. Each row is replicated with common random numbers: replicate `i` uses `base_seed + i * 7919` across all design rows.

This is a **screening design**, not a confirmatory factorial design. Pairwise cell surfaces are exploratory diagnostics. The 27-setting design does not independently identify all 66 pairwise interactions in a 12-factor study; apparent interactions can be aliased with other effects. The confidence intervals currently emitted by the runner are descriptive and do not account for the paired common-random-number structure or the screening-design alias structure. These statistical qualifications are explicitly reserved for V2.0.4; V2.0.3 does not claim to resolve them.

## 4. Checkpointing, failure handling and resume

Each completed design-row/replicate is written as one atomic JSON checkpoint under `OUTPUT/checkpoints/`. Each checkpoint records its design identity, replicate, seed, study fingerprint, annual rows, and a SHA-256 digest of its data payload.

The runner:

- saves each successful replicate immediately;
- records exceptions, including tracebacks, in `failures.json` and continues with other replicates;
- marks a study `incomplete` if any expected replicate is missing;
- returns exit code 2 for an incomplete study;
- validates checkpoint identity, study fingerprint, row count, annual years and payload hash before reuse;
- refuses to resume if the model, runner or experiment settings differ;
- reconstructs annual results, run summaries, main effects, interaction summaries and plots from verified checkpoints.

Example initial run:

```bash
python sensitivity_runner_v2_0_3.py --runs 2 --years 10 --population 80 --output v2_0_3_study
```

Resume an interrupted or incomplete study by repeating the same arguments and adding `--resume`:

```bash
python sensitivity_runner_v2_0_3.py --runs 2 --years 10 --population 80 --output v2_0_3_study --resume
```

Do not change the model or runner source, factors, seed, population, years, or replicate count when resuming. A changed study fingerprint is rejected rather than silently mixing incompatible results. Existing checkpoints can also rebuild aggregate outputs if those aggregate files are missing.

Key outputs:

- `manifest.json` — configuration, source hashes, study fingerprint, status and completion counts;
- `checkpoints/` — one integrity-checked checkpoint per successful replicate;
- `failures.json` — recorded failed attempts and tracebacks;
- `annual_run_results.csv` — annual output and factor settings for completed replicates;
- `run_level_results.csv` — final and time-mean metrics per replicate;
- `main_effects.csv` — marginal means by factor level;
- `pairwise_interactions.csv` — exploratory 3x3 marginal cell summaries and additive departures;
- `main_effect_*.png` — main-effect plots.

## 5. Disaster modelling: deliberately not added to V2.0.3

The V2.0.2/V2.0.3 model and its sensitivity runner do not simulate famine, earthquake or other explicit disaster events. The runner varies only the model parameters already exposed; it cannot create event types or event timing by itself.

The accepted sequencing is to validate the existing resource accounting and reliable multifactorial runner first, then add controlled, separately parameterised shock experiments:

- famine: an explicit temporary resource-supply reduction;
- drought: geographically differentiated production reduction (requires geography-aware production);
- earthquake: localised damage to productive assets or storage, with displacement and recovery represented explicitly.

These are experimental mechanisms, not assumed causes of inequality. A larger disaster catalogue and spatially detailed disaster processes remain later work; spatial disaster modelling may require the V3 geography architecture. No disaster mechanism has been silently inserted into this release.

## 6. V2.0.4 statistical work already identified

The next statistical revision should:

1. Treat common-random-number seeds as replicate blocks and use paired comparisons for factor contrasts.
2. Estimate uncertainty across independent seed blocks, and report the number of independent blocks clearly.
3. Treat the current OA pairwise surfaces as exploratory because pairwise balance does not remove interaction aliasing or make all 66 interactions independently identifiable.
4. Retain the OA as an efficient first-pass screen, then test important interactions with targeted 3x3 factorial experiments across multiple background settings. Consider a larger response-surface design only if those follow-up questions require it.

## 7. Package contents and tests

- `social_dynamics_v2_0_3.py` — simulation model.
- `sensitivity_runner_v2_0_3.py` — multifactorial runner with checkpoint/recovery support.
- `test_v2_0_1_resource_accounting.py` — seven original resource-accounting regression tests, run against the V2.0.3 model.
- `test_v2_0_3_multifactorial.py` — overflow, design, reproducibility, checkpoint, integrity, failure-recovery and resume tests.
- `TEST_REPORT_V2_0_3.md` — recorded verification results.

Run tests:

```bash
python -m pytest -q
```

Dependencies: Python 3, NumPy, pandas, matplotlib and pytest.