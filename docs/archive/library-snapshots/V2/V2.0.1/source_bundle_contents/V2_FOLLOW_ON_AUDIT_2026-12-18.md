# Archived Library snapshot: V2_FOLLOW_ON_AUDIT_2026-12-18.md

**Original Library path:** `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_FOLLOW_ON_AUDIT_2026-12-18.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2 follow-on audit: accounting correction gate and 42-cell screen analysis

**Date:** 18 December 2026  
**Scope:** Follow-on to the V2 audit package supplied in this conversation. This record distinguishes archived execution evidence from work actually executable in the current session.

## 1. Execution-environment and source-provenance check

The current mounted working directory contains the audit ZIP and its report only. The ZIP was inspected directly. It contains the archived 42-cell results and two calibration scripts, but it does **not** contain the reviewed model source, the V2.0.1 corrected model, or the V2.0.1 regression-test module. The scripts import `hunter_gatherer_v2_reviewed` from `/mnt/data/files`, a directory and module not present in the current runtime.

The Library records confirm that the exact V2.0.1 source and test files are indexed, but prior authorised raw-byte materialization attempts failed. Extracted text is not an acceptable substitute for exact executable source bytes. Consequently, no source modification, compilation, pytest run, or integration simulation was performed in this continuation.

This is a hard provenance boundary: I have not reconstructed source code from indexed text or edited V1, reviewed V2, any historical ZIP, or the prior V2.0.1 files.

## 2. Existing 42-cell screen: integrity checks

The archived screen contains **420 run-level rows**, **42 unique parameter cells**, and exactly **10 runs per cell**. There are **10 unique run seeds**, each reused across all 42 cells (common random numbers / paired-seed design). The manifest records 8,400 run-years, 20 years per run, and seed rule `base_seed + run_index * 7919; common random numbers across cells`.

Integrity checks passed for the archived CSV structure: 420 rows; 42 cells; 10 rows in every cell; ten distinct seeds, each represented once per cell. These checks verify the archived output structure, not a fresh execution of the model.

## 3. Descriptive response patterns

The archived cell means show a strong joint influence of resource abundance and storage capacity on mean reserves per person. For example, the lowest grid cell (abundance multiplier 0.75; capacity 2.5) has a mean reserve/person of about 0.903, while the highest cell (1.50; capacity 10.0) is about 6.851. These are model-output responses, not empirically calibrated real-world values.

The food-insecurity metric is notably different: in the archived data it changes strongly with abundance but is almost flat across storage capacity at most abundance levels. At abundance 1.10 and above, the reported mean is zero for most or all capacities. This suggests that the current metric and model structure may make storage-capacity changes primarily affect accumulated reserves rather than this food-insecurity measure. That interpretation needs confirmation against the metric definition and source code; it must not be assumed from the CSV alone.

### Two-way factorial analysis of archived run-level outcomes

I fitted a balanced two-way categorical model to each run-level time-average outcome: abundance level, storage-capacity level, their interaction, and run-seed blocking. The unit of observation was the simulation run (420 rows), not annual rows. This is an exploratory re-analysis of the archived screen. The reported classical F-test p-values rely on linear-model residual assumptions and only ten independent seed trajectories; they are not confirmatory evidence. No multiplicity-adjusted inferential claims are made.

| Outcome | Abundance F (df 5,369) | Storage F (df 6,369) | Interaction F (df 30,369) |
|---|---:|---:|---:|
| Mean reserve per person | 7.02e+03 | 1.96e+04 | 584 |
| Food-insecurity rate | 25.5 | 0.196 | 0.0315 |
| Household reserve Gini | 1.12e+03 | 645 | 10.2 |
| Top-decile reserve share | 1.1e+03 | 94.7 | 4.87 |

The reserve-per-person outcome has a large abundance × capacity interaction in this screen: the gain from additional capacity is much larger when abundance is higher. Household reserve Gini and top-decile share also show abundance/capacity response patterns and interactions. By contrast, the food-insecurity response is dominated by abundance in this dataset; its estimated capacity and interaction terms are negligible. This outcome-specific difference is an important reason not to use reserve accumulation alone as a calibration target.

## 4. What this means for the proposed calibration

The 42-cell screen is complete as a **small exploratory screen only**. It is not the confirmatory 42-cell experiment described in the previous audit. The confirmatory target remains 30 independent runs × 100 years per cell = 126,000 run-years, or a separately justified sequential design with pre-specified uncertainty/stopping criteria. The archived 10 × 20 design is underpowered for robust uncertainty estimation and does not justify selecting a calibrated abundance/capacity pair.

Before the confirmatory run, the model must first pass the accounting correction and conservation instrumentation gates. Otherwise, calibration could be distorted by reserve loss at total extinction or by unmeasured flows.

## 5. Implementation and validation work that remains blocked

The recommended next implementation is still appropriate, but cannot be safely performed without exact source bytes:

1. Create a separate corrected V2.0.1 working copy; do not overwrite the reviewed V2 reference.
2. Implement the total-extinction reserve transfer to a persistent commons ledger, preserving the ledger through population regeneration and repeated extinction.
3. Instrument a seasonal resource balance with explicitly defined terms: opening household + commons stores, harvest/inflows, spoilage, consumption, transfers/sharing, sanctions, storage-cap clipping, extinction transfers, and closing household + commons stores. Assert conservation at every relevant transition, allowing only explicitly modelled losses/flows.
4. Add deterministic tests for the existing seven accounting cases plus repeated extinction, no double counting, final-year post-demography ledger output, and end-to-end conservation.
5. Run the approved FIX-001 mobility tests, FIX-002 population-weighted camp-shock normalisation tests, FIX-003 commons-output tests, and FIX-004 multifactor design/analysis tests.
6. Compile, run the CLI smoke test, integration tests, then the 42-cell confirmatory experiment and the named targeted interaction experiments.
7. Capture source hashes, exact configurations, seeds, logs, run-level outputs and analysis; package as a new versioned bundle and read back the uploaded Library copy.

## 6. Exact current status

| Work item | Status at 18 Dec 2026 |
|---|---|
| Inspect audit ZIP and archived outputs | Completed in this continuation |
| Verify 42-cell output structure (420 rows / 42 cells / 10 runs each / common seeds) | Passed on archived files |
| Reanalyse archived 42-cell results at run level | Completed; exploratory only |
| Re-run reviewed V2 baseline from source | Not possible: source bytes absent in current runtime |
| Implement total-extinction commons correction | Blocked: exact V2.0.1 source bytes absent |
| Seasonal flow instrumentation / conservation assertions | Not started; same source blocker |
| Execute seven existing V2.0.1 tests | Not possible: test module bytes absent |
| Add/run FIX-001 to FIX-004 regression tests | Not possible: exact source/runner bytes absent |
| 30 × 100 × 42 confirmatory calibration | Not run; model import unavailable |
| Corrected V2.0.1 package and Library read-back | Not created |

## 7. Required input to unblock execution

Please attach one ZIP containing the exact raw files below (or attach the four files individually):

- `social_dynamics_v2_0_1.py`
- `test_v2_0_1_resource_accounting.py`
- `sensitivity_runner_v2_0_1.py`
- `README_V2_0_1.md`
- Preferably also the exact reviewed reference `hunter_gatherer_v2_reviewed.py` used by the runner, unless it is embedded in the ZIP as a separately hashed file.

Once those raw files are mounted, the work can continue without guessing or reconstructing source.

## 8. Preservation and document status

No V1 source, reviewed V2 source, historical archive, or existing V2.0.1 source file was modified or deleted. This follow-on status report is a new record; it does not overwrite earlier audit history.