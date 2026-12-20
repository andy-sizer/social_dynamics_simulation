# Archived Library snapshot: GITHUB_ACTIONS_SMOKE_TEST_STATUS_2026-12-19.md

**Original Library path:** `/social dynamics/V2/V2.0.4/GITHUB_ACTIONS_SMOKE_TEST_STATUS_2026-12-19.md`  
**Status:** Historical snapshot. Current Git release records and controlled documents take precedence.  
**Preservation note:** Source body is retained; any former project title has been normalised to the current project name in accordance with the project naming decision.

---

# GitHub Actions smoke-test status — 2026-12-19

## Scope

A minimal CI workflow was added only to the isolated test repository `soc-dyn/social_dynamics_simulation`. No Actions workflow was added to the production `andy-sizer/social_dynamics_simulation` repository.

## Workflow configuration

- File: `.github/workflows/connector-smoke.yml`
- Workflow name: `Connector smoke test`
- Workflow ID: `460125857`
- State: `active`
- Default-branch commit adding the workflow: `0471ae6fd7b75bbcaa33456c6c536a9132ba9429`
- Triggers: push to `main`, pull request targeting `main`, and manual `workflow_dispatch`.
- Runner: `ubuntu-latest`.
- Python: 3.13 via `actions/setup-python@v5`.
- Smoke checks: print the Python runtime version and verify `README.md` exists.
- Permissions: `contents: read` only.

The same workflow was also added to the connector test branch as part of the open test pull request. The default-branch version is the authoritative workflow definition for activation.

## Verified execution — PASSED

GitHub Actions run #2 completed successfully:

- Run ID: `50456998012`
- Run URL: https://github.com/soc-dyn/social_dynamics_simulation/actions/runs/50456998012
- Job: `smoke-test`
- Job ID: `155687705320`
- Conclusion: `success`
- All job steps completed successfully, including repository checkout, Python setup, runtime verification, and README check.
- Runtime printed by the job: CPython `3.13.18`.
- Repository checkout resolved the expected default-branch commit `0471ae6fd7b75bbcaa33456c6c536a9132ba9429`.
- The job log confirms `README found`.

The connector successfully retrieved the workflow run, job-step summaries, and full job logs. This verifies that GitHub Actions can check out this private repository and execute Python code, and that the connector can inspect the resulting CI evidence.

## What this test does not prove

This is an infrastructure-only smoke test. It does not install the simulator's dependencies, import or execute the Social Dynamics model, run unit/API/property/integration/regression/statistical tests, or validate scientific behaviour. It is not evidence that the simulator itself passes tests.

## Operating implications and next step

GitHub Actions is a viable execution environment for subsequent controlled simulator tests. The next stage is to design a proper CI workflow against the actual simulator repository structure, dependency specification, and test commands. Do not add or run that workflow in the production `andy-sizer/social_dynamics_simulation` repository until its design and scope have been agreed. The production repository remains untouched.

The isolated connector test pull request remains open and unmerged for inspection: https://github.com/soc-dyn/social_dynamics_simulation/pull/1.