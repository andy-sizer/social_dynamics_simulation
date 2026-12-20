# Archived Library snapshot: README_V2_0_4.md

**Original Library path:** `/social dynamics/V2/V2.0.4/README_V2_0_4.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# Social Dynamics Simulation — V2.0.4

**Status:** source baseline merged into `main`; GitHub Actions Python CI passed on 19 December 2026. Formal `v2.0.4` tag/GitHub Release remains pending verification.  
**Base:** V2.0.3 source release  
**Scope:** statistical inference corrections and a completed multifactorial sensitivity programme. No disaster mechanisms or unrelated social mechanisms were added.

## Repository and verification status

The V2.0.4 source tree is present on `main` following the merge of pull request [#1](https://github.com/andy-sizer/social_dynamics_simulation/pull/1). Merge commit: `f3af834a0f46f137d572e22b5e9e8d96129ea994`. GitHub Actions Python CI run [#21](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50480521370) completed successfully. The formal `v2.0.4` tag/GitHub Release must be treated as pending until created and verified.

## What changed

V2.0.4 retains the V2.0.3 model mechanisms and restartable multifactorial runner, and adds paired common-random-number seed-block inference for high-versus-low main-effect contrasts. It explicitly distinguishes exploratory orthogonal-array interaction surfaces from targeted 3x3 factorial follow-up experiments.

- Common random number seeds are treated as paired replicate blocks.
- Factor-level outcomes are averaged within seed block before high-minus-low contrasts are calculated.
- Standard errors and Student-t 95% intervals are calculated across independent seed blocks.
- The OA's interaction aliasing limitation is quantified with model-matrix rank diagnostics.
- Three pre-specified factor pairs were tested in 3x3 factorials under three backgrounds, with 30 shared seed blocks per cell.
- Targeted interaction contrasts include two-sided t tests and Holm adjustment across 48 contrasts (four interaction contrasts × 12 outcomes) within each pair/background family.

## Five-step programme and completion

1. **Statistical corrections — completed.** Paired seed-block contrasts, uncertainty across independent blocks, and explicit screening/confirmatory distinctions are implemented. Model-matrix diagnostics are reported in `V2_0_4_ANALYSIS_REPORT.md`.
2. **Preliminary experiment — completed.** 27 design rows × 5 replicates = 135/135 simulations; 10 years; initial population 80; zero failures. This was a machinery/statistical verification run, not the definitive study.
3. **Full sensitivity experiment — completed.** 27 rows × 30 replicates = 810/810 simulations; 100 years; initial population 200; zero failures.
4. **Targeted interaction experiments — completed.** Three factor pairs × three backgrounds × nine factorial cells × 30 seed blocks = 2,430/2,430 simulations; 100 years; initial population 200; zero failures.
5. **Evaluation and documentation — completed.** Statistical results, limitations, test evidence, and release contents are recorded in the analysis and test reports.

## Targeted interaction pairs

- `resource_abundance_multiplier × storage_capacity_per_adult`
- `annual_mortality × storage_capacity_per_adult`
- `concentration × cooperation`

Background settings:

- `central`: V2 baseline settings for all non-pair factors.
- `scarcity_unpredictable`: non-pair factors set to their low levels (resource abundance 0.75, predictability 0.25, concentration 0, mobility 0, cooperation 0, sanction strength 0, spoilage 0.24, storage capacity 2.5, annual mortality 0.04, annual birth probability 0.015, competitive effort 0.30, skill variation 0.24); the two factors in the pair are set by the 3x3 grid.
- `abundance_predictable`: non-pair factors set to their high levels (resource abundance 1.25, predictability 1, concentration 0.50, mobility 1, cooperation 1, sanction strength 1, spoilage 0, storage capacity 7.5, annual mortality 0.01, annual birth probability 0.055, competitive effort 0, skill variation 0); the two factors in the pair are set by the 3x3 grid.

## Important interpretation limits

- The 27-row OA is a screening design. Its pairwise balance does not make all 66 two-factor interactions independently identifiable.
- With 12 three-level factors, the main-effects model has 25 columns (intercept plus 24 main-effect degrees of freedom) and rank 25 on the 27 rows. Adding all 66 two-factor interactions creates 289 columns but the design matrix rank is only 27. Extensive aliasing is therefore unavoidable.
- `main_effects.csv` contains descriptive marginal means and descriptive intervals. Inferential high-minus-low results should be taken from `paired_block_contrasts.csv`, not the old marginal interval columns.
- Targeted interaction 95% intervals are unadjusted Student-t intervals. Holm-adjusted p-values control the family-wise error rate within each pre-specified pair/background family of 48 outcome/contrast tests. The three backgrounds and three factor pairs are treated as separate planned contexts; cross-context comparisons are descriptive, not a single globally corrected family.
- The targeted contrast basis uses linear and quadratic contrasts for each factor. Four coefficients describe the 3x3 interaction pattern; they are not raw cell differences and should be interpreted with the stated coding.
- The tested factor pairs were selected before these targeted experiments based on theoretical relevance and the screening programme. These results do not validate every possible pairwise interaction.
- A 30-block design gives an initial uncertainty estimate, not a universal guarantee of statistical power. Effect sizes and uncertainty should be considered together.
- No famine, drought, earthquake, epidemic or other explicit disaster mechanism was introduced in V2.0.4.

## Key files

- `implementations/python/src/social_dynamics.py` — simulation model.
- `implementations/python/src/sensitivity_runner.py` — 27-row multifactorial screening runner with checkpoint/resume and paired block contrasts.
- `implementations/python/src/targeted_interactions.py` — targeted 3x3 interaction experiment runner with checkpoint/resume.
- `implementations/python/tests/test_resource_accounting.py` — inherited resource-accounting regression tests.
- `implementations/python/tests/test_statistics.py` — statistical and runner regression tests.
- `implementations/python/tests/test_targeted_interactions.py` — interaction contrast and alias-capacity tests.
- `V2_0_4_ANALYSIS_REPORT.md` — full programme results and interpretation.
- `TEST_REPORT_V2_0_4.md` — test and experiment verification evidence.

## Reproduce

```bash
cd implementations/python
python -m pip install -r requirements.txt
PYTHONPATH=src python -m pytest -q tests
python src/sensitivity_runner.py --runs 30 --years 100 --population 200 --output v2_0_4_full_sensitivity
python src/targeted_interactions.py --runs 30 --years 100 --population 200 --output v2_0_4_targeted_interactions
```

Dependencies are listed in `requirements.txt`. The published verification data and manifests are supplied separately in the evidence archive.