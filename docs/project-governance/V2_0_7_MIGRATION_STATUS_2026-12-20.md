# V2.0.7 Library-to-Git Migration — Progress Record

**Date:** 20 December 2026  
**Workstream:** V2.0.7 documentation governance and migration  
**Status:** In progress; Git is the canonical documentation destination, but the Library audit and migration are not complete.

## Completed and merged

- PR #21 merged: V2.0.4 historical project-management archive (13 records plus index), updated inventory and migration progress record.
  - Merge commit: `9379b75608d382439193b34490f05a2912214a80`.

- PR #19 merged: documentation governance, initial Library inventory, current group/research/geography design records, V2.0.6 release completion record, README and docs index.
  - Merge commit: `124402264d8f40beb84e1371e3eab715e072c984`.
- PR #20 merged: V3 master document register and V3 decision/requirements ledger, with their authority statements corrected to Git.
  - Merge commit: `70e57826bb34fe915f0228caa2049772251fcc82`.
- V2.0.4 historical project-management control archive prepared in this branch (13 records plus archive index); PR #21 is merged at `9379b75608d382439193b34490f05a2912214a80`.

## Inventory snapshot

The Library root contained 151 entries: 36 folders and 115 files. The 115 files comprise 73 Markdown, 11 Python, 10 ZIP, 10 CSV, 5 PNG, 2 JSON, 2 DOCX and 2 TXT files.

## Verification and workflow

- The V2.0.6 release baseline remains at commit `5f32c1d8ef680013196834907aced7cd614878de`; no model source was modified in this workstream.
- PR #19 and #20 changed documentation only. The repository's Python CI workflow is path-filtered to Python source/tests and its own workflow file, so no CI run was triggered for those documentation-only changes. GitHub reported zero status checks; no tests are claimed.
- Library source files have not been deleted or modified.
- The migration preserves historical status statements but adds dated Git archive notes where old status could be misleading.

## Remaining migration work

1. Complete PR #21 review and merge.
2. Compare all remaining Library Markdown files against Git; migrate missing current/controlled records and catalogue exact duplicates.
3. Review the V2.0.6 records for stale status and ensure Git has the authoritative corrected versions.
4. Decide whether historical Python files and source ZIPs are already represented by Git tags/releases or require archival import.
5. Catalogue CSV/JSON datasets, result archives and images; calculate checksums if their bytes can be safely exported.
6. Decide on large binary storage (Git history versus release assets or external archival storage) before importing them.
7. Complete a path-by-path disposition for all 151 Library entries.
8. Only after verification, mark Library records as archived/read-only; do not bulk-delete the Library.

## Explicit non-completion

This progress record does not claim that the entire Library has migrated. The Library remains an untouched transitional archive for all items not yet reconciled.
