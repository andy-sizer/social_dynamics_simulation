# Archived Library snapshot: GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-19.md

**Original Library path:** `/social dynamics/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-19.md`  
**Status:** Historical snapshot. Current Git release records and controlled documents take precedence.  
**Preservation note:** Source body is retained; any former project title has been normalised to the current project name in accordance with the project naming decision.

---

# Git workflow capability assessment — 19 December 2026

## Current operating position

The connected GitHub integration can inspect repositories and perform Git Data API operations: create blobs, trees and commits, create branches, and advance branch references. It can also inspect GitHub Actions and pull requests. It is not a local Git working tree and cannot execute the simulator itself. The temporary container can inspect and test local files, but its network cannot resolve `github.com` for a direct Git clone/push.

A separate `soc-dyn` repository experiment established that the connector can create and inspect branches, commits and pull requests, and that GitHub Actions can execute Python in a private repository. The minimal Actions smoke test passed; it was infrastructure-only, not a simulator test.

## V2.0.4 source verification

The canonical source archive, `Social_Dynamics_V2_0_4_source_package.zip`, was materialized from the Project Library into the temporary workspace. Its SHA-256 is:

`5467f4e9d1e4a5e0bb0346e4e5a8c222e2ab4ee1bfd3d092ebf438f082b18e23`

The original extracted source test suite passed locally: **23 passed** using Python 3.13.5. No source files were altered. This result applies only to the temporary workspace; it is not repository-side CI evidence.

## Git-native bootstrap performed

Production repository: `andy-sizer/social_dynamics_simulation`, using the `andy-sizer` GitHub connection.

- `main` was inspected at commit `5167935d6b8ed5670c85ff3643f58b7860a1bf74`.
- Created branch `bootstrap/v2.0.4-git-native` from `main`.
- Created a Git blob for `.github/workflows/python-ci.yml`.
- Created a new Git tree based on the existing root tree, deleting `.github/workflows/import-v2-0-4-baseline.yml` and adding `.github/workflows/python-ci.yml`.
- Created commit `08b13f8a3f932c00281d1c8274ea24fe572f207d` and advanced the bootstrap branch reference.

The new workflow is ordinary CI for pushes and pull requests. It installs the Python requirements, runs pytest and compiles the source/tests. It has not yet been exercised against the V2.0.4 suite because the source files are not yet present on the branch.

## Remaining source-transfer limitation

The connector's `create_blob` operation requires the complete file content in its request. It does not accept a local container path and cannot read the temporary workspace. The Library reader does not extract ZIP archives. Consequently, although the original ten package files are available locally and were tested there, they have **not** yet been transferred byte-for-byte into Git through the currently available connector interface.

No source code has been reconstructed, and no model/test file has been changed in Git. Do not treat the local 23-pass result as a GitHub Actions result.

## Version-control safeguards and current status

- `main` remains unchanged by the Git-native bootstrap commit.
- The ZIP importer has been removed only on the unmerged bootstrap branch; it remains on `main` until a merge.
- No pull request, merge, V2.0.4 release tag, or V2.0.5 development branch has been created.
- Do not merge or tag until the exact original source files are committed, source integrity is checked, and repository-side CI passes.
- V2.0.4 remains a frozen scientific baseline. No model changes have been made.

The bootstrap branch is a partial infrastructure step, not a published V2.0.4 source baseline.

## CI trigger adjustment

The first push triggered run `50459016811`. It failed at `Set up Python` because the source tree and `implementations/python/requirements.txt` had not yet been committed; dependency installation, pytest and compilation were skipped. This did not run the simulator or test the model. The workflow was adjusted to run only when `implementations/python/**` changes. That adjustment is commit `991dfbddf8c20bc234162fb059adea48d3af9af8`, now the bootstrap branch head. The next source commit will trigger CI after the required project files are in place.