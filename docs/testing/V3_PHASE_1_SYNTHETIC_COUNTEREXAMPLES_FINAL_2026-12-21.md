# V3 Phase 1 — Synthetic Affiliation Counterexamples: Final Status

**Date:** 21 December 2026  
**Repository:** `andy-sizer/social_dynamics_simulation`  
**Branch:** `v3/phase-1-social-group-foundation`  
**Pull request:** [#41](https://github.com/andy-sizer/social_dynamics_simulation/pull/41) — open, draft, mergeable, unmerged  
**Latest PR head:** `13c0bb4aa98691aa1a5d321cc298a16023f1c12a`  
**Verified code/test head:** `ac02bd4ad5474b263d6430dc4b751c926dcb5bd8` (later commits changed documentation, register and PR description only)

## Work completed

- Added six deterministic synthetic counterexamples:
  1. Frequent incidental association without cooperation.
  2. Rare encounters with reciprocal cooperation.
  3. Kinship without persistent affiliation.
  4. Strong non-kin relationship.
  5. Persistent community affiliation with intermittent party co-participation.
  6. Sparse meaningful social tie.
- Added `social_affiliation_scenarios.py` and a deterministic runner comparing the H1 association screen with separately stipulated scenario conditions.
- Added API-03 contract: `docs/api-contracts/V3_SYNTHETIC_AFFILIATION_SCENARIO_API_CONTRACT_001.md`.
- Added scientific diagnostic note: `docs/research-direction/V3_SYNTHETIC_AFFILIATION_COUNTEREXAMPLES_001.md`.
- Added AFF-SYN-001–011 to the test matrix.
- Updated V3-DOC-007 to version 0.19.
- Updated PR #41 with scope, verification and review boundaries.

## Results under default H1

Default H1 uses a minimum of three opportunities and an association-rate threshold of 0.6.

| Scenario | Opportunities | Associations | Rate | H1 candidate? | Stipulated affiliation? | Diagnostic |
|---|---:|---:|---:|---:|---:|---|
| Frequent incidental association | 5 | 5 | 1.00 | Yes | No | False positive |
| Rare cooperation | 2 | 1 | 0.50 | No | Yes | False negative |
| Kinship without affiliation | 4 | 3 | 0.75 | Yes | No | False positive |
| Strong non-kin relationship | 4 | 3 | 0.75 | Yes | Yes | Agreement |
| Fission-fusion party switching proxy | 5 | 2 | 0.40 | No | Yes | False negative |
| Sparse social tie proxy | 5 | 1 | 0.20 | No | Yes | False negative |

The two false positives and three false negatives demonstrate that recurrent association alone is too narrow to stand in for persistent social affiliation. These are outcomes from stipulated synthetic examples, not empirical estimates or claims about any species.

## Important scope qualification

The fission-fusion and sparse-network cases are **dyadic proxies only**. They do not yet instantiate multiple individuals, explicit party rosters, overlapping parties, group-membership intervals, network density, or party-switching events. A separate multi-individual network fixture is required before those can be treated as structural fission-fusion or sparse-network simulations.

The scenario context labels (cooperation, care, kinship, etc.) are annotations and are not evidence consumed by H1. No automatic group-boundary inference or group-registry mutation occurs.

## Verification — all passed

Phase 1 test inventory: **55 tests**:
- 22 registry/diagnostics tests.
- 21 affiliation-evidence tests.
- 12 synthetic counterexample tests.

GitHub Actions against code/test head `ac02bd4ad5474b263d6430dc4b751c926dcb5bd8`:
- V3 Python Prototype CI run `50723959447`: **success**.
- V3 Affiliation Experiment CI run `50723959376`: **success**.
- V3 Affiliation Scenario CI run `50723959399`: **success** — 12 tests passed, 100% line and branch coverage, compilation passed.
- Repository Python CI run `50723959386`: **success**, including repository Python regression tests.

Later commits through PR head `13c0bb4aa98691aa1a5d321cc298a16023f1c12a` changed documentation/register/PR description only; verified source and tests are unchanged.

## Scientific status and next work

No scientific affiliation mechanism has been accepted. H1 remains a weak screening hypothesis, not a probability of affiliation or validated tie-strength measure.

The next substantive modelling step is a **multi-individual network/party fixture** that explicitly represents:
- persistent community memberships;
- temporary party rosters and party switching;
- individuals who are alone or outside parties;
- sparse networks with isolated individuals and a small number of persistent ties;
- party co-participation separately from group affiliation.

After that, typed interaction observations (cooperation, care, conflict, avoidance, neutral association) can be considered as independent evidence streams, with their own operational definitions and API contract.

## Document-control status

Git is the canonical working source. V3-DOC-007 v0.19, API-03, the counterexample design note and test matrix are committed on the PR branch. This Library file is a verified archival status snapshot, not an independently authoritative specification. PR #41 remains draft and unmerged. V2.0.6 remains unchanged.

---

**Migration note (28 December 2026):** Preserved as a dated verification snapshot for the V3 Phase 1 synthetic affiliation counterexample work. The PR and branch state described in the original text are historical; PR #41 was subsequently merged into `v3.0.1` at `2026-12-21T05:27:41Z`. Current implementation and scientific status are governed by the current GitHub contracts, tests and decision registers. This report is not empirical validation or approval of an endogenous group-affiliation mechanism.
