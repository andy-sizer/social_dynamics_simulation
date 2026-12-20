# V2.0.7 Library-to-Git Migration — Progress Record

**Date:** 20 December 2026  
**Workstream:** V2.0.7 documentation governance and migration  
**Status:** In progress. Six migration PRs are merged; a first-pass file-by-file disposition now covers all 115 Library files. Content, provenance and checksum verification remain incomplete.

## Verified repository state

- Repository: `andy-sizer/social_dynamics_simulation`
- Default branch: `main`
- Main commit after PR #24: `40b95b0342fef414681fd162deea04141377e781`
- V2.0.6 release baseline remains frozen. No model source changes have been made as part of V2.0.7.

## Completed and merged migration PRs

| PR | Scope | Merge commit |
|---|---|---|
| #19 | Documentation governance, initial inventory, current research/design records and corrected V2.0.6 release completion record | `124402264d8f40beb84e1371e3eab715e072c984` |
| #20 | V3 master document register and decision/requirements ledger | `70e57826bb34fe915f0228caa2049772251fcc82` |
| #21 | V2.0.4 historical project-management control archive (13 records plus index) | `9379b75608d382439193b34490f05a2912214a80` |
| #22 | Migration inventory/progress correction | merged before PR #23 |
| #23 | Corrected inventory/progress, verified PR #22 history and Library/Git scope | `eb89a08e44f38c46adb7310f4d010693d121a77c` |
| #24 | Mandatory branch-synchronisation policy and demographic-regulation design note | `40b95b0342fef414681fd162deea04141377e781` |

All six PRs are merged. The mandatory workflow policy is now documented: fetch/pull the latest target branch before PR/merge, resolve conflicts, run relevant checks, and re-check the target immediately before merging.

## Library inventory and first-pass disposition

A fresh recursive listing returned 151 entries: 36 folders and 115 files. File types: 73 Markdown, 11 Python, 10 ZIP, 10 CSV, 5 PNG, 2 JSON, 2 DOCX and 2 TXT.

The Git tree API returned 124 total tree entries, comprising 90 tracked file blobs and directory entries. An earlier inventory statement incorrectly described 124 as the number of file blobs; this has been corrected.

The new `docs/project-governance/LIBRARY_FILE_DISPOSITION_REGISTER.md` lists all 115 Library file paths and gives each a first-pass disposition. This is a useful audit map, not yet proof of content equivalence. It distinguishes:
- migrated/consolidated documents;
- same-name Git counterparts needing content comparison;
- historical/superseded status records;
- historical Python sources needing comparison with tags/releases;
- data and binary assets needing content inspection and checksums;
- Markdown records still requiring an explicit canonical destination decision.

## What has been migrated or preserved

- Documentation governance and Git-as-authoritative-source guidance.
- Current research direction and consolidated group, kinship, household, stability, geography and initial-composition design notes.
- V3 master document register and decision/requirements ledger.
- Thirteen V2.0.4 historical project-control records plus archive index.
- Corrected V2.0.6 release completion record in Git.
- Mandatory branch-synchronisation policy.
- Provisional demographic-regulation level design note.
- README and documentation index links.

## Remaining work

1. Complete content-level comparison of all same-name Markdown counterparts and resolve every "pending" Markdown item in the disposition register.
2. Compare historical Python files against Git tags/releases and retain provenance for any source not recoverable from Git.
3. Inspect ZIP contents and manifests; compare duplicate CSV/JSON/PNG/DOCX assets by checksums.
4. Choose storage for large datasets (Git, Git LFS, release assets or retained archive) based on measured size and duplication.
5. Update the stale Library-side V2.0.6 release-status record if a safe, verified Library write route is available. No Library writes or deletions have been completed.
6. Keep the Library intact as a transitional archive until reconciliation is complete and retirement is explicitly approved.

## CI and test claims

PRs #19–#24 are documentation-only. The Python CI workflow is path-filtered, so no Python tests are claimed for these changes. V2.0.6's separately verified release checks remain recorded in the release completion record.

## Release boundary

V2.0.7 remains an active documentation/governance migration workstream. Do not tag or publish V2.0.7 until content/provenance reconciliation, binary/data decisions, final checks and release records are complete. V2.0.6 remains unchanged and frozen.
