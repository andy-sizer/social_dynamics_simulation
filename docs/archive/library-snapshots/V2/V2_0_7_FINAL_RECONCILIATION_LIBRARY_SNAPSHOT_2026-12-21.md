# V2.0.7 final Library reconciliation — 21 December 2026

**Repository:** andy-sizer/social_dynamics_simulation  
**Final reconciliation PR:** #37 — merged  
**PR #37 merge commit:** `3f6180b81ad8089e5ed1fa977cf2c35afc1636f0`  
**Final status-record PR:** #38 — merged  
**Current main commit:** `0c66bfc7d6e00e81f2011608e1637949c80cafbb`

## 1. Inventory reconciliation

The recursive Library listing was repeated on 21 December 2026:

- 151 entries total: 36 folders and 115 files.
- File types: 73 Markdown, 2 TXT, 11 Python, 10 ZIP, 10 CSV, 2 JSON, 5 PNG and 2 DOCX.
- The Git disposition register contains 115 file-level rows; every current Library file path is represented exactly once.
- All 75 Markdown/TXT files have canonical, consolidated or historical-snapshot destinations in Git.
- All 11 Python Library entries are represented by eight unique historical source files, with duplicate aliases and original paths recorded.
- Main after PR #37 was verified at commit `3f6180b81ad8089e5ed1fa977cf2c35afc1636f0`; its recursive tree contains 197 entries, including 142 tracked file blobs.
- PR #38 then merged the final status-record update at `0c66bfc7d6e00e81f2011608e1637949c80cafbb`.

This confirms path-level accounting and destination mapping. It does not claim byte identity for every migrated document.

## 2. Non-text asset disposition

| Family | Total | Inspected / checksummed | Retained without raw-byte export |
|---|---:|---:|---:|
| ZIP | 10 | 7 | 3 |
| CSV / JSON / PNG / DOCX | 19 | 6 | 13 |
| **Total** | **29** | **13** | **16** |

The 16 assets that could not be exported as raw bytes have a final preservation disposition: retain unchanged in the Library. Do not retry the failed export operation in this migration, delete, deduplicate, or claim equivalence. They are accounted for but remain byte-level unverified.

The 13 inspected non-text assets have SHA-256 records in the Git asset-audit documents. Duplicate candidates with identical parsed text or equal file sizes are not described as byte-identical unless a hash comparison supports that claim.

## 3. Storage decision

- Large ZIP datasets and historical result sets remain Library-held evidence; they are not placed in ordinary Git history.
- The V2.0.6 paired-contrast CSV remains in the Library as the verified byte source. Its SHA-256, size and structure are recorded in the Git asset audit.
- The V2.0.4 and V2.0.6 large evidence archives remain in the Library with checksum and archive metadata recorded in Git.
- No Library asset is deleted or moved by this reconciliation.
- The Library remains the retained archive and is not retired.

## 4. V2.0.6 release-status correction

The stale Library completion-status record has been corrected. The published tag is `V2.0.6`, targeting commit `5f32c1d8ef680013196834907aced7cd614878de`. The GitHub Release was published on 20 December 2026 at 10:25:42 UTC. The earlier pending-status wording is retained as a separately named historical snapshot.

## 5. Git records

The following repository records carry the full file-level register, inventory, audit details and migration history:

- `docs/project-governance/LIBRARY_FILE_DISPOSITION_REGISTER.md`
- `docs/project-governance/LIBRARY_MIGRATION_INVENTORY.md`
- `docs/project-governance/V2_0_7_MIGRATION_STATUS_2026-12-20.md`
- `docs/project-governance/V2_0_7_FINAL_RECONCILIATION_2026-12-21.md`
- `docs/archive/asset-audits/LIBRARY_ZIP_ASSET_AUDIT_2026-12-20.md`
- `docs/archive/asset-audits/LIBRARY_TABULAR_IMAGE_DOCUMENT_AUDIT_2026-12-20.md`

## 6. Acceptance

The 115-file inventory and disposition reconciliation is complete. Text and historical-source migration is complete at the documented destination level. The 16 raw-byte-unavailable assets are explicitly retained in the Library, not falsely represented as migrated. No scientific model source or V2.0.6 baseline was changed.

All 19 migration PRs #19–#37 are merged. PR #38 also merged the final status update. No further migration code change is required to complete this reconciliation.

---

**Archive note (28 December 2026):** This is the preserved ChatGPT Library source version, retained for historical provenance and content comparison. The canonical, expanded GitHub document is `docs/project-governance/V2_0_7_FINAL_RECONCILIATION_2026-12-21.md`. Do not treat this snapshot as a separate active specification or overwrite the canonical GitHub document with it.
