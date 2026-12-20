# Archived Library snapshot: V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-19.md

**Original Library path:** `/social dynamics/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-19.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.4 repository baseline execution status — 19 December 2026

## Current status

The original V2.0.4 source archive has been recovered from the Project Library, its SHA-256 independently verified, and its extracted test suite run successfully in a temporary workspace. The production GitHub repository has a Git-native bootstrap branch with ordinary CI configured, but the original source files have **not yet** been transferred into Git. V2.0.4 is therefore not published in the repository.

## Source package verification

- Archive: `Social_Dynamics_V2_0_4_source_package.zip`
- SHA-256: `5467f4e9d1e4a5e0bb0346e4e5a8c222e2ab4ee1bfd3d092ebf438f082b18e23`
- Contents: ten original files — three model/runner modules, three test modules, requirements, README, test report and analysis report.
- Local command: `python -m pytest -q`
- Local result: **23 passed**, Python 3.13.5.
- Source files were not modified during this verification.

This is temporary-workspace evidence only. It is not evidence of a GitHub Actions run.

## Git-native bootstrap

Production repository: `andy-sizer/social_dynamics_simulation`; account: `andy-sizer`.

- `main` was inspected at `5167935d6b8ed5670c85ff3643f58b7860a1bf74` before the bootstrap change.
- Created branch `bootstrap/v2.0.4-git-native` from `main`.
- Removed `.github/workflows/import-v2-0-4-baseline.yml` on that branch.
- Added `.github/workflows/python-ci.yml` for ordinary push/pull-request testing.
- Created commit `08b13f8a3f932c00281d1c8274ea24fe572f207d`.
- `main` remains unchanged; the branch has not been merged.

## Source-transfer blocker

The GitHub connector supports Git blob/tree/commit operations, but `create_blob` requires file contents as a request argument and cannot read the temporary container path. The Library reader cannot extract the ZIP archive. Therefore the ten original files remain outside the repository. No source code has been reconstructed or edited to work around this limitation.

The ordinary CI workflow has not yet run against V2.0.4 because its source and tests are not present on the branch. The local 23-pass result must not be represented as repository-side verification.

## Release and version-control safeguards

- Git-native bootstrap branch: created; infrastructure only.
- ZIP importer: removed on bootstrap branch only; remains on `main` until merge.
- V2.0.4 source files in production Git repository: not yet transferred.
- Repository-side test run: not yet performed.
- Pull request, merge, `v2.0.4` tag/release and V2.0.5 development branch: not created.
- V2.0.4 model: unchanged and remains frozen.

Keep the bootstrap branch unmerged. Do not tag or create the V2.0.5 branch until the exact original source files are committed, hashes are checked, and GitHub Actions passes the complete suite.

## Separate experiment evidence

`V2_0_4_experiment_evidence.zip` remains a separate immutable evidence asset, not a runtime dependency. Its recorded SHA-256 is `dc01d9e3518410232bf299d9472f2b8b7dfb8499de2b2fe163d08551ed7c017c`.

## CI bootstrap check and adjustment

The first push of the bootstrap branch triggered run `50459016811`, which failed at the `Set up Python` step because the expected `implementations/python/requirements.txt` did not yet exist. Dependency installation, pytest and compilation were skipped. This was a premature infrastructure-trigger failure; it did not execute or test the V2.0.4 model.

The workflow was then adjusted to trigger only when files under `implementations/python/**` change. The adjustment is in commit `991dfbddf8c20bc234162fb059adea48d3af9af8`. The latest bootstrap branch head is therefore `991dfbddf8c20bc234162fb059adea48d3af9af8`. The next relevant source-file commit will trigger the CI workflow once the Python project files are present.