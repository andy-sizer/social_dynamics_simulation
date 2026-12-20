# V2.0.4 Repository and Release Status Addendum

**Date:** 19 December 2026  
**Status:** Source baseline merged and CI verified; formal tag/release pending verification.

## Repository record

- Repository: `andy-sizer/social_dynamics_simulation`
- Pull request: [#1 — Introduce PR-based repository workflow](https://github.com/andy-sizer/social_dynamics_simulation/pull/1), closed and merged.
- Source commit on PR head: `d3ebb969217053bf687b088a3d8922b407306274`.
- Merge commit on `main`: `f3af834a0f46f137d572e22b5e9e8d96129ea994`.
- GitHub Actions Python CI run #21: [50480521370](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50480521370), conclusion **success**.

## Source identity

| Repository path | Git blob SHA |
|---|---|
| `implementations/python/src/social_dynamics.py` | `b23baf16ddb790f568d8f76354afa58688ff6d51` |
| `implementations/python/src/sensitivity_runner.py` | `c045bdafb37a1dfdfd03be70e3b9123285c1b89c` |
| `implementations/python/src/targeted_interactions.py` | `d44d32c552b8942e12982c33667942748a77ceb0` |

The test modules are under `implementations/python/tests/`; dependencies are in `implementations/python/requirements.txt`. Release notes and reports are under `docs/release-notes/`.

## Verification distinction

The local V2.0.4 test suite passed **23 tests**, and local compilation passed. GitHub Actions run #21 independently completed the configured pytest and compileall workflow successfully. The experiment programme separately completed 135 preliminary, 810 full-screening and 2,430 targeted-interaction simulations, with zero recorded failures in each manifest.

## Formal release boundary

The formal `v2.0.4` tag/GitHub Release has not been confirmed in this record. A lookup for the `v2.0.4` commit ref returned no commit. Create the tag only after confirming the intended baseline commit, then verify that the tag points to it. Create `work/v2.0.5` from that exact tagged baseline, not from an unrelated later commit.

## CI preparation for V2.0.5

The Python CI workflow's push filters must include `work/**` for the agreed `work/v2.0.5` branch. Its test step label should be version-neutral. The CI workflow should also run when its own configuration changes. These corrections are included in the documentation-reconciliation branch and require the normal pull-request review and merge process.

## Preservation

This addendum changes no V2.0.4 model source, tests, experiment outputs or scientific conclusions. Earlier dated status records remain unchanged as historical snapshots; this addendum supersedes their repository-pending conclusions for the state recorded here.
