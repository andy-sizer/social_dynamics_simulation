# V2.0.4 — Test and experiment verification report

**Date:** 2026-12-18  
**Python:** 3.13.5 (workspace runtime)  
**Status:** all automated tests passed; all three experiment manifests complete.

## Automated tests

Command:

```bash
python -m pytest -q
```

Result: **23 passed**.

Coverage includes inherited resource-accounting regression tests, multifactorial design balance, paired seed-block statistical calculations, checkpoint integrity/resume/failure behaviour, and the four orthogonal 3x3 interaction contrast basis and OA model-rank limitation.

## Experiment manifests

| Experiment | Expected | Completed | Failures | Years | Initial population | Status |
|---|---:|---:|---:|---:|---:|---|
| Preliminary screening check | 135 | 135 | 0 | 10 | 80 | complete |
| Full OA screening | 810 | 810 | 0 | 100 | 200 | complete |
| Targeted 3x3 interactions | 2,430 | 2,430 | 0 | 100 | 200 | complete |

The preliminary experiment used five replicates per OA row. The full screening and targeted interaction experiments used 30 common seed blocks. Each experiment has a manifest and per-simulation checkpoints in the evidence archive.

## Output integrity

- Preliminary: 135 completed simulations; no missing simulations; `failures.json` empty.
- Full screening: 810 completed simulations; no missing simulations; `failures.json` empty.
- Targeted interactions: 2,430 completed simulations; no missing simulations; `failures.json` empty.
- Targeted contrast output: 432 rows = 3 factor pairs × 3 backgrounds × 12 outcomes × 4 orthogonal interaction coefficients; every row uses 30 seed blocks.
- Full paired main-effect output: 12 factors × 12 outcomes × 2 windows = 288 paired high-minus-low contrasts; each uses 30 seed blocks.
- The OA model matrix has rank 25 for the 25-column main-effects model, and rank 27 for the 289-column model including every two-factor interaction, demonstrating the interaction aliasing constraint.

## Important statistical qualifications

`main_effects.csv` is descriptive. Inferential main-effect contrasts are in `paired_block_contrasts.csv`, which respects common-random-number pairing. OA pairwise interaction tables remain exploratory. Targeted interaction tests use orthogonal 3x3 contrasts, unadjusted 95% t intervals, and Holm-adjusted p-values within each pair/background family of 48 tests. Cross-background comparisons are not globally adjusted.

## Scope

No disaster mechanisms were introduced. V2.0.3 and earlier releases were not modified by the V2.0.4 work.


## Hosted GitHub Actions verification — 19 December 2026

The local test result above is distinct from the repository-side CI execution. After the V2.0.4 source files were committed, GitHub Actions Python CI run #21 completed successfully:

- Run ID: `50480521370`
- Source commit: `d3ebb969217053bf687b088a3d8922b407306274`
- Workflow: Python CI
- Conclusion: **success**
- Run: https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50480521370

The workflow installed the declared requirements, ran `python -m pytest -q tests` with `PYTHONPATH=src`, and compiled `src` and `tests` using `compileall`. This is hosted software verification; it does not rerun or replace the three scientific experiment programmes described above.
