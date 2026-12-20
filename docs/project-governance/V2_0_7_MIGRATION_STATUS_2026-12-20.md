# V2.0.7 Library-to-Git Migration — Progress Record

**Date:** 20 December 2026  
**Workstream:** V2.0.7 documentation governance and migration  
**Status:** In progress. Fourteen migration PRs (#19–#32) are merged. All 75 Library Markdown/TXT files have canonical or archival Git destinations. The Library's 75 Markdown/TXT files now have canonical or archival Git destinations. Eight unique legacy Python source contents from 11 Library entries are archived; seven of ten ZIPs and six of 19 tabular/image/DOCX assets have been inspected. Eight unique legacy Python source contents from 11 Library entries are archived in Git. All 115 Library files have a first-pass disposition; selected content comparisons and historical record migrations are complete. Full content/provenance/checksum reconciliation remains outstanding.

## Verified repository state

- Repository: `andy-sizer/social_dynamics_simulation`
- Default branch: `main`
- Main commit after PR #32: `d2c87fc75a30198634d986551ac5c38ac66b859e`
- Current Git tree snapshot: 129 entries, including 93 file blobs.
- V2.0.6 remains frozen. No model source changes have been made as part of V2.0.7.

## Completed and merged migration PRs

| PR | Scope | Merge commit |
|---|---|---|
| #19 | Initial documentation governance, inventory and current research/design records | `124402264d8f40beb84e1371e3eab715e072c984` |
| #20 | V3 master document register and decision/requirements ledger | `70e57826bb34fe915f0228caa2049772251fcc82` |
| #21 | V2.0.4 historical project-management control archive | `9379b75608d382439193b34490f05a2912214a80` |
| #22 | Migration inventory/progress correction | merged before PR #23 |
| #23 | Corrected inventory/progress and PR #22 history | `eb89a08e44f38c46adb7310f4d010693d121a77c` |
| #24 | Mandatory branch-synchronisation policy and demographic-regulation design note | `40b95b0342fef414681fd162deea04141377e781` |
| #25 | First-pass path-by-path disposition for all 115 Library files | `d0758f2b49cafe95f7e99464ca5de00fde818e3a` |
| #26 | Reconciled project architecture, project structure/document control and historical V2.0.4 status snapshot | `43fac089de00dc659552ddb56dfefee011a75065` |
| #27 | Migration status/inventory updated through PR #26 | `a3ff30be10b53f82bec3dfe8a662cf2e95ea29d4` |
| #28 | V2.0.3 test report and V2.0.5 readiness/version-control records archived | `d1b359aeec46885f46baabe7f30ff89a11a51382` |
| #29 | Eight unique historical Python source contents archived; exact duplicates documented | `47bf7c10918dd4e8c3413ea87e7d4c65f3bf7c96` |
| #30 | ZIP asset audit: seven of ten inspected and checksummed | `3dbc279ec77bfd87cfba7ac4a68f864e80be7d13` |
| #31 | CSV/JSON/image/DOCX audit: six of 19 assets checksummed | `1a66f58d64b6279d80f454dabe81fc8cf06f7778` |
| #32 | Remaining 33 Markdown/TXT records archived; all 75 text records mapped | `d2c87fc75a30198634d986551ac5c38ac66b859e` |

## Library inventory and disposition

A recursive listing returned 151 entries: 36 folders and 115 files (73 Markdown, 11 Python, 10 ZIP, 10 CSV, 5 PNG, 2 JSON, 2 DOCX and 2 TXT).

The file-by-file first-pass disposition is in `docs/project-governance/LIBRARY_FILE_DISPOSITION_REGISTER.md`. It is not a claim of complete content equivalence. Selected content comparisons have identified:
- expanded Git versions of the V3 registers and V2.0.6 scientific review;
- old Library authority statements that must not be restored;
- a full historical V2.0.4 repository-status snapshot now archived;
- the project structure and software architecture documents reconciled with current Git authority and layout.

## Historical records preserved

- V2.0.4 project-management control pack: 13 records plus index.
- V2.0.4 repository/release status snapshot dated 19 December 2026.
- V2.0.3 test report snapshot.
- V2.0.5 pre-development readiness snapshot.
- V2.0.5 version-control decision snapshot.

Historical status documents are explicitly marked as snapshots; they do not override current Git tags, releases or controlled records.

## Historical Python source archive in progress

The 11 Library Python entries have been read and exact-text compared. They contain 8 unique contents; three reviewed-model copies and two sensitivity-runner copies are exact duplicates. The eight unique files are being preserved under `historical-source/` with original Library paths and duplicate aliases recorded in a manifest. This is archival only; no old source is active or executed.

## ZIP asset audit in progress

Seven of ten Library ZIPs have been materialised and inspected; checksums, member counts and uncompressed sizes are recorded in the ZIP asset audit. Three raw-byte exports were not authorised and remain unresolved. Large experiment archives are not being added to normal Git history.

## CSV/JSON/image/DOCX audit in progress

Six of 19 assets were materialised and checksummed; 13 raw-byte exports were not authorised. Exact parsed-text matches were found for the two baseline manifests and the two baseline summaries, but byte identity is not claimed. The V2.0.6 paired-contrast CSV is a useful small reproducibility asset; remaining data and image decisions are listed in the asset audit.

## Markdown/TXT migration status

All 75 Library Markdown/TXT records now have canonical or archival destinations in Git. Thirty-three additional snapshots are indexed under `docs/archive/library-snapshots/`. Former project-title wording was normalised in the new archival copies. The source Library is unchanged.

## Current text migration result

All 75 Library Markdown/TXT files now have canonical/consolidated or archival destinations in Git. The first-pass disposition register has no remaining Markdown/TXT entries marked unmapped. Eleven Library Python entries are preserved as eight unique historical source contents under `historical-source/`.

The current Git main tree at this update contains 141 tracked file blobs (196 tree entries). This count is not a measure of migration completeness.

## Remaining work

1. Complete content-level comparison of the remaining Markdown records, particularly V2.0.3/V2.0.4 status, GitHub capability and transfer-procedure records.
2. Compare historical Python sources against Git tags/releases and preserve provenance for any source not recoverable from Git.
3. Inspect ZIP contents/manifests and compare duplicate CSV/JSON/PNG/DOCX assets by checksums.
4. Decide storage for large datasets (Git, Git LFS, release assets or retained archive) based on measured size and duplication.
5. Update the stale Library-side V2.0.6 release-status record only if a safe, verified Library write route can be used. No Library files have been changed or deleted.
6. Keep the Library intact until all dispositions and any retirement decision are complete.

## CI and test claims

PRs #19–#32 were documentation/archive-only. The Python CI workflow is path-filtered, so no Python tests are claimed for these changes. V2.0.6's separately verified release checks remain recorded in the release completion record.

## Release boundary

V2.0.7 remains an active documentation/governance migration workstream. Do not tag or publish it until remaining content/provenance reconciliation, binary/data decisions, final checks and release records are complete. V2.0.6 remains unchanged and frozen.
