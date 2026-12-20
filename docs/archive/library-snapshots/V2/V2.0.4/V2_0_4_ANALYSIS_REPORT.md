# Archived Library snapshot: V2_0_4_ANALYSIS_REPORT.md

**Original Library path:** `/social dynamics/V2/V2.0.4/V2_0_4_ANALYSIS_REPORT.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.4 — Statistical and sensitivity analysis report

**Project:** Social Dynamics Simulation  
**Date:** 2026-12-18  
**Baseline:** V2.0.3  
**Programme:** the five-step sequence accepted by the user; all five steps completed.

## Executive summary

V2.0.4 completes the agreed statistical work without adding disaster mechanisms or changing the model's substantive social mechanisms. The preliminary runner check completed 135 simulations, the full multifactorial screening completed 810 simulations, and targeted interaction experiments completed 2,430 simulations. All three experiment manifests report `complete`, all expected checkpoints are present, and no simulation failures were recorded. The test suite passes 23 tests.

The main methodological correction is to treat the common random-number seed as the independent replicate block. Factor contrasts are now calculated within seed block and uncertainty is estimated across the 30 independent blocks. The orthogonal-array (OA) remains a screening design only. Targeted 3x3 factorials provide follow-up evidence for three pre-specified factor pairs under three backgrounds.

## Step 1 — Statistical corrections

### Paired common-random-number analysis

The OA runner assigns seed `base_seed + run_index * 7919` to the same replicate index across every design row. Consequently, runs sharing a `run_index` are intentionally paired by their random-number stream. Treating the row-level runs as independent would discard that pairing and could misstate uncertainty.

For each factor and outcome, V2.0.4:

1. averages the outcome over OA rows at each factor level within each seed block;
2. calculates the high-minus-low difference within each seed block;
3. estimates the mean paired difference and standard error across independent seed blocks; and
4. calculates a two-sided 95% Student-t interval using `n_blocks - 1` degrees of freedom.

The full study contains 30 independent seed blocks. Each paired contrast reports its block count. The file `paired_block_contrasts.csv` is the inferential main-effect contrast output. `main_effects.csv` retains descriptive marginal summaries; its marginal confidence intervals are not the corrected paired inference and must not be used as if they accounted for the common-random-number design.

### Screening-design aliasing

A model-matrix diagnostic used two orthogonal contrasts for each three-level factor:

- intercept + 12 main effects: 25 columns, rank 25 on the 27-row OA;
- intercept + 12 main effects + all 66 two-factor interactions: 289 columns, rank 27 on the same 27 rows.

The full pairwise model is therefore severely underdetermined. The 27-row OA can estimate the specified main-effect model, but cannot independently identify all 66 two-factor interactions. Pairwise marginal cell tables and additive-departure summaries from the OA remain exploratory diagnostics, not confirmatory interaction estimates.

## Step 2 — Preliminary experiment

Manifest: `v2_0_4_preliminary_5rep/manifest.json`.

- 27 OA rows × 5 replicates = 135 expected simulations.
- 135 completed; 0 failures; 0 missing.
- 10 simulated years; initial population 80.
- The run was resumed once and rebuilt from verified checkpoints.

This was intentionally a smaller verification workload. It checked execution, paired contrast output, checkpoint reuse and aggregate rebuilding. It was not the definitive 100-year sensitivity study.

## Step 3 — Full sensitivity experiment

Manifest: `v2_0_4_full_sensitivity/manifest.json`.

- 27 OA rows × 30 replicates = 810 expected simulations.
- 810 completed; 0 failures; 0 missing.
- 100 simulated years; initial population 200.
- Common seed blocks: 30; base seed: 20261120; seed increment: 7919.
- The run was resumed eight times; verified checkpoints were reused.

### Illustrative paired high-minus-low screening effects

The following are time-mean outcome contrasts from `paired_block_contrasts.csv`. They are high-level screening effects averaged over the OA settings of the other factors, not causal effects outside this model and parameter range.

| Outcome | Factor | High-minus-low | 95% paired CI |
|---|---|---:|---:|
| Household reserve Gini | Storage capacity per adult | -0.1626 | [-0.1646, -0.1606] |
| Household reserve Gini | Annual mortality | +0.1363 | [+0.1342, +0.1385] |
| Household reserve Gini | Resource abundance multiplier | -0.0595 | [-0.0617, -0.0572] |
| Top 10% reserve share | Annual mortality | +0.0747 | [+0.0727, +0.0767] |
| Top 10% reserve share | Storage capacity per adult | -0.0708 | [-0.0726, -0.0690] |
| Food insecurity rate | Storage capacity per adult | -0.0621 | [-0.0639, -0.0603] |
| Food insecurity rate | Annual mortality | +0.0480 | [+0.0466, +0.0493] |
| Mean reserve per person | Storage capacity per adult | +2.4704 | [+2.4602, +2.4806] |
| Mean reserve per person | Resource abundance multiplier | +0.7889 | [+0.7800, +0.7978] |

These values are model-output contrasts over the tested low and high parameter settings. They do not establish universal empirical relationships. The near-zero population contrasts are also important: population is constrained by the model's demographic and target-population rules, so not every output is sensitive to every factor.

## Step 4 — Targeted 3x3 interaction experiments

The targeted study manifest reports 2,430/2,430 completed simulations and zero failures:

`3 factor pairs × 3 backgrounds × 9 cells per 3x3 factorial × 30 seed blocks = 2,430`.

All runs used 100 simulated years, initial population 200, and the same 30 seed blocks (base seed 20261120; increment 7919). The full run-level results and 432 interaction-contrast summaries are included in the evidence archive.

### Pre-specified factor pairs

1. Resource abundance multiplier × storage capacity per adult.
2. Annual mortality × storage capacity per adult.
3. Concentration × cooperation.

### Background settings

- **Central:** all non-pair factors at the model baseline.
- **Scarcity/unpredictability:** non-pair factors at their low screening levels.
- **Abundance/predictability:** non-pair factors at their high screening levels.

The two factors under test are always assigned by the 3x3 grid; their values are not overridden by the background profile. Full numeric settings are listed in `README_V2_0_4.md` and the experiment manifest.

### Interaction contrast method

Each 3x3 table is decomposed using linear `[-1, 0, 1]` and quadratic `[1, -2, 1]` contrasts for each factor. Their four tensor-product coefficients (`linear_x_linear`, `linear_x_quadratic`, `quadratic_x_linear`, `quadratic_x_quadratic`) form an orthogonal basis for the four interaction degrees of freedom. Each coefficient is calculated within each common seed block, then summarized across 30 blocks.

The CSV reports unadjusted 95% Student-t intervals and two-sided t-test p-values. Holm adjustment is applied across 48 tests (four interaction contrasts × 12 outcomes) within each factor-pair/background family. The three backgrounds and three pairs are treated as separate planned contexts; cross-context comparisons are descriptive and not globally multiplicity-adjusted. Deterministic zero-variance contrasts are assigned p=1 when the contrast is identically zero.

### Selected findings

- The mortality × storage interaction on household reserve Gini has a substantial negative linear-by-linear coefficient in all three backgrounds: approximately -0.114 (central), -0.137 (scarcity/unpredictable), and -0.106 (abundance/predictable). The corresponding within-family Holm-adjusted p-values are below 0.01 in all three backgrounds. This indicates that the joint response is not adequately described by simply adding the two main effects in this model and tested range.
- The same mortality × storage pair shows strong interaction contrasts for food insecurity, particularly in the scarcity/unpredictability background (linear-by-linear approximately -0.139; 95% interval about [-0.145, -0.134]).
- Resource abundance × storage capacity shows large interaction structure in mean reserve per person, including a central-background linear-by-linear coefficient of approximately +1.628 (95% interval about [1.595, 1.660]).
- Concentration × cooperation shows more context-dependent patterns. For example, the scarcity/unpredictability background has a positive linear-by-linear coefficient for household reserve Gini (approximately +0.030; 95% interval about [+0.025, +0.037]), while several corresponding central or abundance-background coefficients are near zero. This is a reason not to generalize interaction claims from one background alone.

These are results for the specified model, factors, level ranges and background profiles. They are not evidence that these relationships necessarily occur in real societies. The follow-up tests cover three selected pairs, not every possible pairwise interaction.

## Step 5 — Evaluation and limitations

### What the programme establishes

- The runner supports a reproducible 27-row multifactorial screening design with paired seed-block inference.
- The full screening workload and all three targeted 3x3 follow-ups completed without failed simulations.
- The OA's inability to identify the full set of pairwise interactions is quantified rather than merely noted.
- Three selected interaction pairs have now been tested under multiple backgrounds, using matched seed blocks and family-wise adjustment within each pair/background.

### What it does not establish

- It does not establish that all possible interactions have been explored.
- It does not guarantee statistical power for every outcome or every small effect; 30 blocks is the chosen initial replication level.
- It does not establish external empirical validity. Parameter ranges, model structure, and output measures remain model assumptions.
- It does not add famine, drought, earthquake, epidemic, warfare or other disaster events. Those remain separate future mechanisms and must not be confused with the current parameter-sensitivity work.
- It does not justify interpreting statistical significance alone as substantive importance; effect magnitude and model meaning remain central.

## Release decision

The five-step V2.0.4 statistical and sensitivity programme is complete. The package is suitable as a separately versioned V2.0.4 research release candidate, subject to the usual source-package read-back and release verification. V2.0.3 and earlier releases remain unchanged.