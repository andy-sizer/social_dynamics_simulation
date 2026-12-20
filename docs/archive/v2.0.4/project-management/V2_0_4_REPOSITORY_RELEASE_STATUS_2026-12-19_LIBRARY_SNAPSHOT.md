# Archived Library snapshot: V2.0.4 repository and release status (19 December 2026)

**Archive purpose:** Preserve the complete Library status snapshot as historical evidence.  
**Superseded by:** Current V2.0.4 release records in Git and the V2.0.6/V2.0.7 release governance records.  
**Important:** Statements below were accurate only as of the snapshot date and must not be treated as current status.


# V2.0.4 Repository and Release Status Addendum

**Date:** 19 December 2026  
**Applies to:** Social Dynamics Simulation V2.0.4  
**Status:** Current repository-status record; supersedes earlier repository-pending statements for the state recorded below.  
**Canonical Library location:** `/social dynamics/V2/V2.0.4/`

## 1. Current status

The V2.0.4 source files have been transferred to the production GitHub repository, read back and verified. Pull request #1 has been merged into `main`, and the GitHub Actions Python CI run for the source commit completed successfully.

This completes the repository source-transfer and CI-verification stages. It does **not** by itself establish that the formal `v2.0.4` Git tag or GitHub Release has been created.

## 2. GitHub record

- **Repository:** `andy-sizer/social_dynamics_simulation`
- **Pull request:** [#1 — Introduce PR-based repository workflow](https://github.com/andy-sizer/social_dynamics_simulation/pull/1)
- **PR state:** closed and merged
- **Source commit on PR head:** `d3ebb969217053bf687b088a3d8922b407306274`
- **Merge commit on `main`:** `f3af834a0f46f137d572e22b5e9e8d96129ea994`
- **CI workflow:** Python CI
- **CI run:** #21; run ID `50480521370`
- **CI conclusion:** `success`
- **CI run URL:** https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50480521370

The successful CI workflow installs `implementations/python/requirements.txt`, runs `python -m pytest -q tests` with `PYTHONPATH=src`, and compiles `src` and `tests` using `compileall`.

## 3. Verified source paths and Git blob identities

The active source filenames are unversioned, as required by the project naming convention:

| Repository path | Git blob SHA |
|---|---|
| `implementations/python/src/social_dynamics.py` | `b23baf16ddb790f568d8f76354afa58688ff6d51` |
| `implementations/python/src/sensitivity_runner.py` | `c045bdafb37a1dfdfd03be70e3b9123285c1b89c` |
| `implementations/python/src/targeted_interactions.py` | `d44d32c552b8942e12982c33667942748a77ceb0` |

The tests are located in `implementations/python/tests/`, and the dependency list is `implementations/python/requirements.txt`. The release overview, test report and analysis report are in `docs/release-notes/`.

## 4. Test and experiment evidence

- Local V2.0.4 suite: **23 passed**.
- Local Python compilation: passed.
- GitHub Actions Python CI run #21: **success**.
- Preliminary experiment: 135/135 complete, zero failures.
- Full multifactorial screening: 810/810 complete, zero failures.
- Targeted interaction experiments: 2,430/2,430 complete, zero failures.

The local test result and hosted CI result are distinct executions and should remain separately identified in reports. The three experiment totals are the scientific experiment evidence; CI is software verification, not a substitute for those experiments.

## 5. Tag and next-version branch status at snapshot time

A GitHub commit lookup for `v2.0.4` returned “No commit found”; the `work/v2.0.5` ref was likewise not found. On the evidence available at the time of this addendum:

- Formal `v2.0.4` tag / GitHub Release: **not yet created or not yet visible; must be created and verified**.
- `work/v2.0.5` branch: **not yet created**.

These are historical statements and are superseded by later verified release records.

## 6. CI workflow correction required before V2.0.5

The current Python CI push branch filter included `main`, `bootstrap/**`, `development/**` and `v2/**`, but the agreed V2.0.5 working branch name was `work/v2.0.5`. That name was not matched by the push filter. Pull requests targeting `main` were covered, but pushes to the working branch would not trigger CI.

The record recommended adding `work/**` to the push branch patterns and changing the step label from “Run V2.0.4 tests” to “Run Python tests”. Later workflow history supersedes this recommendation.

## 7. Historical-record handling

Earlier records dated 18 and 19 December that say source transfer, merge or CI were pending were retained as historical snapshots. Their status statements were superseded by later records. Do not delete or silently rewrite those earlier records.

## 8. Version boundary

V2.0.4 remains frozen to model changes. This addendum recorded repository and release administration only; it authorised no change to model source, tests, experiment results, manifests or scientific conclusions. New model development was assigned to V2.0.5.

## 9. Subsequent documentation/CI reconciliation recorded in the snapshot

A second pull request, [#2 — Reconcile V2.0.4 release records and prepare V2.0.5 CI](https://github.com/andy-sizer/social_dynamics_simulation/pull/2), was opened from `docs/v2.0.4-reconciliation`. It updated the GitHub release README and test report, added the repository-status addendum, and corrected the CI push filters to include `work/**`. GitHub Actions run #23 (ID `50483142947`) completed successfully, including dependency installation, pytest and compileall. PR #2 was described as open and mergeable in this snapshot; later repository history supersedes that intermediate state.
