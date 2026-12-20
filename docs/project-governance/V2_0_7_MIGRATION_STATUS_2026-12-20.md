# V2.0.7 Library-to-Git Migration — Progress Record

**Date:** 20 December 2026  
**Workstream:** V2.0.7 documentation governance and migration  
**Status:** In progress. Eight migration PRs (#19–#26) are merged. All 115 Library files have a first-pass path disposition; selected Markdown comparisons and additional archival migrations are complete. Full content/provenance/checksum reconciliation remains outstanding.

## Verified repository state

- Repository: `andy-sizer/social_dynamics_simulation`
- Default branch: `main`
- Main commit after PR #26: `43fac089de00dc659552ddb56dfefee011a75065`
- V2.0.6 remains frozen. No model source changes have been made as part of V2.0.7.

## Completed and merged migration PRs

| PR | Scope | Merge commit |
|---|---|---|
| #19 | Documentation governance, initial inventory, current research/design records and corrected V2.0.6 release completion record | `124402264d8f40beb84e1371e3eab715e072c984` |
| #20 | V3 master document register and decision/requirements ledger | `70e57826bb34fe915f0228caa2049772251fcc82` |
| #21 | V2.0.4 historical project-management control archive (13 records plus index) | `9379b75608d382439193b34490f05a2912214a80` |
| #22 | Migration inventory/progress correction | merged before PR #23 |
| #23 | Corrected inventory/progress and PR #22 history | `eb89a08e44f38c46adb7310f4d010693d121a77c` |
| #24 | Mandatory branch-synchronisation policy and demographic-regulation design note | `40b95b0342fef414681fd162deea04141377e781` |
| #25 | First-pass path-by-path disposition for all 115 Library files | `d0758f2b49cafe95f7e99464ca5de00fde818e3a` |
| #26 | Reconciled project architecture, project structure/document control, and historical V2.0.4 status snapshot | `43fac089de00dc659552ddb56dfefee011a75065` |

All eight PRs are merged. The mandatory branch-synchronisation policy is now documented and was followed for these changes: each feature branch was created from the latest main, and main was fetched/rechecked immediately before merging.

## Library inventory and Git tree

A fresh recursive Library listing returned 151 entries: 36 folders and 115 files. File types: 73 Markdown, 11 Python, 10 ZIP, 10 CSV, 5 PNG, 2 JSON, 2 DOCX and 2 TXT.

At the current main commit, the Git tree has 129 entries, including 93 tracked file blobs. Earlier snapshots recorded 90 file blobs before PRs #25 and #26; the current count is higher because migration documents have been added. Tree counts are not proof of Library completeness.

The file-by-file first-pass disposition is in `docs/project-governance/LIBRARY_FILE_DISPOSITION_REGISTER.md`.

## Content comparison and reconciliation completed

- The Library `PROJECT_STRUCTURE.md` has been adapted into `docs/project-governance/PROJECT_STRUCTURE_AND_DOCUMENT_CONTROL.md`, correcting the former statement that the Library remains authoritative.
- The Library `REPOSITORY_ARCHITECTURE.md` has been reconciled into `docs/architecture/REPOSITORY_ARCHITECTURE.md`; its five governing principles are retained, with actual Git structure and authority updated.
- The full 19 December V2.0.4 repository-status Library snapshot is preserved under `docs/archive/v2.0.4/project-management/`, clearly marked historical and superseded.
- V3 decision and master registers in Git are expanded/reconciled versions; obsolete statements that the Library remains authoritative were not restored.
- The Git V2.0.6 long-horizon scientific review is substantially expanded relative to the Library snapshot and is the current scientific review record.
- Mandatory Git branch-synchronisation policy and the provisional demographic-regulation level design note are in Git and indexed.

## Remaining work

1. Complete content-level comparison of the remaining Markdown records, especially V2.0.3/V2.0.4/V2.0.5 status and capability-assessment records.
2. Compare all historical Python sources against Git tags/releases and retain provenance for any source not recoverable from Git.
3. Inspect ZIP contents/manifests and compare duplicate CSV/JSON/PNG/DOCX assets by checksum.
4. Decide storage for large datasets (Git, Git LFS, release assets or retained archive) based on measured size and duplication.
5. Update the stale Library-side V2.0.6 release-status record only if a safe, verified Library write route can be used. No Library files have been changed or deleted.
6. Keep the Library intact until all dispositions and any retirement decision are complete.

## CI and test claims

PRs #19–#26 were documentation-only. The Python CI workflow is path-filtered, so no Python tests are claimed for these changes. V2.0.6's separately verified release checks remain recorded in the release completion record.

## Release boundary

V2.0.7 remains an active documentation/governance migration workstream. Do not tag or publish it until remaining content/provenance reconciliation, binary/data decisions, final checks and release records are complete. V2.0.6 remains unchanged and frozen.
