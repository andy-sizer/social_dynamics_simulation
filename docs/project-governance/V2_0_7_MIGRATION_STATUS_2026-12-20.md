# V2.0.7 Library-to-Git Migration — Progress Record

**Date:** 20 December 2026  
**Workstream:** V2.0.7 documentation governance and migration  
**Status:** In progress. Four migration PRs are merged; path-by-path reconciliation of the 151-entry Library remains outstanding.

## Verified repository state

- Repository: `andy-sizer/social_dynamics_simulation`
- Default branch: `main`
- Current main commit at this update: `f052a694cb5d536274139c71b3fedd1f3c89916f`
- V2.0.6 release baseline remains frozen. No model source changes have been made as part of the V2.0.7 documentation migration.

## Completed and merged migration PRs

| PR | Scope | Merge commit |
|---|---|---|
| #19 | Documentation governance, initial inventory, current research/design records and corrected V2.0.6 release completion record | `124402264d8f40beb84e1371e3eab715e072c984` |
| #20 | V3 master document register and decision/requirements ledger | `70e57826bb34fe915f0228caa2049772251fcc82` |
| #21 | V2.0.4 historical project-management control archive (13 records plus index) | `9379b75608d382439193b34490f05a2912214a80` |
| #22 | Migration inventory/progress correction | merged; current main `f052a694cb5d536274139c71b3fedd1f3c89916f` |

All four PRs are merged. There is no remaining PR #21 review/merge task.

## Library inventory

A fresh recursive listing of `/social dynamics` returned 151 entries: 36 folders and 115 files. File types: 73 Markdown, 11 Python, 10 ZIP, 10 CSV, 5 PNG, 2 JSON, 2 DOCX and 2 TXT.

The repository tree contains 124 tracked blobs at the current main commit. The count difference is not itself a migration metric: Git includes source, tests and workflows not in the Library, while the Library contains folders, duplicates and historical/binary assets.

## What has been migrated or reconciled

- Documentation governance and Git-as-authoritative-source guidance.
- Current research direction and consolidated group, kinship, household, stability, geography and initial-composition design notes.
- V3 master document register and decision/requirements ledger.
- Thirteen V2.0.4 historical project-control records plus an archive index.
- V2.0.6 release completion record corrected in Git to reflect the published tag/release.
- README and documentation index links.

Existing Git scientific-model records cover the V2.0.6 demographic diagnostics, evidence register, long-horizon study and scientific review. Library versions need content-level comparison before any replacement or duplicate import.

## CI and test claims

The migration PRs were documentation-only. The Python CI workflow is path-filtered, so these PRs did not trigger the Python test suite. No tests are claimed for those documentation-only PRs. V2.0.6's separately verified release checks remain recorded in its release completion document.

## Outstanding work

1. Assign a path-by-path disposition to every one of the 115 Library files.
2. Compare all remaining Markdown records with the current Git tree; migrate missing authoritative records and archive superseded status notes.
3. Compare historical Python sources with Git tags/releases to prove recoverability.
4. Inspect ZIP contents and checksum duplicate candidates, including repeated manifests, CSVs, validation archives and images.
5. Decide storage for data/binary assets (Git, Git LFS or release assets) based on content, size and duplication.
6. Update the stale Library-side V2.0.6 release-status record if the Library write path can be safely verified; no Library writes or deletions have been completed.
7. Keep the Library intact as a transitional archive until reconciliation is complete and retirement is explicitly approved.

## Release boundary

V2.0.7 is the documentation/governance migration workstream. It must not alter the frozen V2.0.6 model. Do not tag or publish V2.0.7 until the migration scope and completion criteria have been met and the final checks are recorded.
