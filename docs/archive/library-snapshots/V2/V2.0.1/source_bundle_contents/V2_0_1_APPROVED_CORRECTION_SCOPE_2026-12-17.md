# Archived Library snapshot: V2_0_1_APPROVED_CORRECTION_SCOPE_2026-12-17.md

**Original Library path:** `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_APPROVED_CORRECTION_SCOPE_2026-12-17.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.1 approved correction scope and implementation specification

**Date:** 17 December 2026  
**Status:** User-approved correction scope; implementation pending access to executable source bytes.  
**Version boundary:** Applies only to Social Dynamics Simulation V2.0.1. Preserve V1, the original reviewed V2, and all historical ZIP archives unchanged.

## Approved corrections

### V2.0.1-FIX-001 — Make mobility control camp reassignment
**Decision:** Confirmed by user, 17 December 2026.

The initial camp assignment is performed at the start of the simulation. Subsequent camp reassignment must occur only when the configured mobility probability is met. Remove the unconditional end-of-year `assign_camps(...)` call. Ensure the probability is interpreted consistently (one reassignment decision per year, unless the existing model specification says otherwise).

**Acceptance checks:**
- mobility = 0: no post-initial reassignment;
- mobility = 1: reassignment at every eligible annual decision;
- intermediate mobility: empirical reassignment frequency is consistent with the configured probability over repeated seeded runs;
- household identity and stores remain intact when camp membership changes.

### V2.0.1-FIX-002 — Population-weighted resource-shock normalisation
**Decision:** Confirmed by user, 17 December 2026.

When camp-level concentration is intended to redistribute a fixed aggregate resource pool, normalise camp shocks using camp population weights, not the unweighted mean across camps. The weighted mean multiplier must equal one:

`sum(camp_population[i] * normalised_shock[i]) / sum(camp_population) == 1`

Use the active population assigned to each camp as the weight, and define/document the zero-population camp handling. This correction should preserve aggregate supply across concentration settings apart from explicitly modelled stochastic season-level abundance.

**Acceptance checks:**
- weighted mean shock multiplier equals one within floating-point tolerance;
- unequal camp populations do not create a concentration-dependent change in aggregate resource supply;
- equal-sized camps reduce to the familiar unweighted normalisation;
- edge cases with empty camps are handled without division by zero.

### V2.0.1-FIX-003 — Report the commons reserve
**Decision:** Confirmed by user, 17 December 2026.

Add `commons_store` to annual model records and to the sensitivity runner's metric definitions and outputs. Keep the commons reserve distinct from household stores and other resource metrics. Preserve it in run-level summaries and report it explicitly in total-extinction cases.

**Acceptance checks:**
- annual output contains the commons reserve;
- runner exports it in annual and run-level data;
- total extinction and repeated extinction cases preserve a traceable commons balance;
- metric documentation states units, aggregation rule, and population-at-risk applicability.

### V2.0.1-FIX-004 — Replace OAT-only sensitivity runner with multifactor design
**Decision:** Confirmed by user, 17 December 2026.

The runner must support designed multifactor experiments, estimate main effects and interactions, retain reproducible configurations/seeds/source hashes, and report uncertainty at the independent simulation-run level. Do not attempt an impractically large full five-level factorial across all 12 parameter families.

The initial multifactor programme must implement the protocol's specified interaction families:
1. Cooperation × resource scarcity.
2. Cooperation × sanctions.
3. Resource predictability × storage capacity.
4. Mobility × camp-level concentration.
5. Mortality × birth probability.
6. Scarcity × initial resource inequality only after a separately documented initial-inequality mechanism exists.

Use a documented fractional-factorial or other defensible screening design for broader main-effect screening, followed by targeted factorial experiments for the named interactions. Preserve a baseline and common run seeds for paired comparisons. The simulation run—not annual rows—is the independent unit. Report sample size, mean, median, standard deviation, 95% uncertainty intervals, paired differences, effect sizes, and suitable distribution-aware/bootstrap intervals for skewed or bounded outcomes. Apply multiplicity control or clearly label exploratory comparisons.

The exact design resolution, factor coding/levels, run count, and allocation of replication should be documented before execution. Do not label the full sensitivity programme complete until all planned experiments have actually run and outputs have been checked.

## Implementation and verification gates

1. Obtain the exact raw source files for `social_dynamics_v2_0_1.py`, `test_v2_0_1_resource_accounting.py`, `sensitivity_runner_v2_0_1.py`, and `README_V2_0_1.md`.
2. Modify only a new corrected V2.0.1 working copy; preserve original source snapshots.
3. Add regression tests for all four corrections, including mobility endpoints/intermediate rates, weighted resource conservation under unequal camp sizes, commons output, and multifactor design-matrix/main-effect/interaction recovery on controlled synthetic cases.
4. Run the seven existing deterministic resource-accounting tests plus the new regression tests.
5. Run compile/CLI checks, a small smoke experiment, and integration checks.
6. Create a new corrected source ZIP, verify its entry list and SHA-256, upload it to `/social dynamics/V2/V2.0.1/source_bundle_contents/`, then read back and verify.
7. Keep the full scientific sensitivity programme separate from smoke tests and mark it incomplete until executed.

## Current blocker

The four source files are indexed and text-readable in Files, but previous direct path checks and authorised raw-byte materialization failed. Do not reconstruct executable source from extracted text or claim implementation/test success without the exact raw bytes. The user has attempted re-upload; a single ZIP containing the four exact files may be needed if they still fail to mount.

## Decision-register status

The four correction decisions are confirmed in this record. The authoritative V2 decision/requirements register has not yet been located or updated; registration there remains pending. This record is a persistent decision note, not a claim that the authoritative register has been updated.