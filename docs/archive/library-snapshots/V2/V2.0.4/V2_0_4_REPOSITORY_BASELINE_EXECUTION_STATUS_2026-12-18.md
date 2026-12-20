# Archived Library snapshot: V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-18.md

**Original Library path:** `/social dynamics/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-18.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.4 repository baseline execution status — 2026-12-18

## Summary

The V2.0.4 source and evidence packages have been recovered from the Project Library and inspected. The source package's test suite passes in the current execution environment. The GitHub repository still contains only the previously published language-neutral scaffolding; the V2.0.4 source baseline has not yet been committed, tagged, or branched.

## Source package verification

- Source archive: `Social_Dynamics_V2_0_4_source_package.zip`
- SHA-256: `5467f4e9d1e4a5e0bb0346e4e5a8c222e2ab4ee1bfd3d092ebf438f082b18e23`
- Contents: model module, multifactorial sensitivity runner, targeted-interactions runner, three test modules, requirements, README, test report, and analysis report.
- Test command: `python -m pytest -q`
- Result: **23 passed** (17.06 seconds) using Python 3.13.5 and pytest 9.0.2 in the current environment.

## Experiment evidence archive verification

- Evidence archive: `V2_0_4_experiment_evidence.zip`
- SHA-256: `dc01d9e3518410232bf299d9472f2b8b7dfb8499de2b2fe163d08551ed7c017c`
- ZIP integrity check: passed.
- Contents: 3,393 files, approximately 166.4 MB uncompressed, across three experiment sets:
  - Preliminary: 135 completed simulations; 142 files.
  - Full sensitivity: 810 completed simulations; 817 files.
  - Targeted interactions: 2,430 completed simulations; 2,434 files.
- These are experiment outputs, manifests, tables, and checkpoints. They are evidence artefacts, not runtime inputs required to execute the model. Preserve the archive as a separate immutable evidence asset rather than placing thousands of checkpoints in the source tree.

## GitHub state

- Repository: `andy-sizer/social_dynamics_simulation` (private; connected account `andy-sizer`).
- `main` currently points to `71c455d6cf52a54d23dc4b072c3ef19d70adbcc6` (`Adopt language-neutral repository architecture`).
- That commit is repository scaffolding only, not the V2.0.4 baseline.
- No V2.0.4 release tag or `work/v2.0.5` branch has been created.

## Outstanding blocker

The available GitHub connector can create UTF-8 text files and Git blobs from text/base64 strings, but this execution path does not provide a direct transfer of the locally materialized ZIP or extracted source files into GitHub. The source package is binary ZIP content; it must not be misrepresented as a source-tree commit or tagged as a completed release. A reliable binary upload route (or a user-provided GitHub upload of the source package) is needed before the baseline commit can be completed.

## Required next sequence

1. Transfer the complete source package into the repository in a usable structure (not merely a pointer to the Library file).
2. Commit and inspect the resulting `main` tree.
3. Run the test suite against the repository copy and record the result.
4. Create the immutable `v2.0.4` tag/release at that verified commit.
5. Create `work/v2.0.5` from that exact commit and verify both refs.

Until these steps are complete, V2.0.4 remains frozen in the Project Library, but is not yet published as a source baseline in GitHub.