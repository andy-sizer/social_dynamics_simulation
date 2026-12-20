# V2.0.7 final Library reconciliation — 21 December 2026



## Final reconciliation addendum — 21 December 2026

The live Library listing and Git repository were rechecked on 21 December 2026.

### Inventory reconciliation

- Recursive Library listing: **151 entries = 36 folders + 115 files**.
- File-type totals independently reproduced: 73 Markdown, 2 TXT, 11 Python, 10 ZIP, 10 CSV, 2 JSON, 5 PNG and 2 DOCX.
- The file-level register contains **115 rows** and every one of the 115 current Library file paths has exactly one corresponding register row; no Library file is omitted.
- Git main was verified at commit 951f913834adffb7422785d240c7273e21b19efc (the PR #35 status follow-up commit). Its recursive tree contains 141 tracked file blobs. The repository contains the documented canonical and historical destinations for the migrated text and Python material.
- All 75 Markdown/TXT records have canonical, consolidated or historical-snapshot destinations. This is a content/provenance migration, not a claim that every destination is byte-identical to its Library source.
- All 11 Python Library entries are represented by eight unique historical source files; duplicate aliases and original paths remain recorded in the source archive manifest.

### Final non-text disposition

| Family | Count | Verified in Git / checksum audit | Final disposition |
|---|---:|---:|---|
| ZIP | 10 | 7 inspected and SHA-256 recorded; 3 raw exports unavailable | Keep all ten in the Library as immutable evidence; checksums/manifests in Git where available; no ZIP added to ordinary Git history |
| CSV / JSON / PNG / DOCX | 19 | 6 materialised and SHA-256 recorded; 13 raw exports unavailable | Keep all nineteen in the Library; six have verified audit metadata, thirteen remain checksum/content-unverified |
| Python | 11 | 11 entries compared; 8 unique contents | Eight unique historical files retained in Git; duplicate aliases recorded |

The **16 raw-byte-unavailable assets** (3 ZIP plus 13 tabular/image/document assets) now have a final preservation disposition: retain unchanged in the Library; do not attempt another export in this migration; do not delete, deduplicate or claim equivalence. They are accounted for, but their byte-level contents remain unverified. This is an explicit archival-retention decision, not an assertion that the bytes were migrated.

### Data-storage decision

- Large ZIP datasets and historical CSV result sets remain Library-held evidence. They are not placed in ordinary Git history.
- The V2.0.6 paired-contrast CSV (19,557 bytes; SHA-256 recorded in the tabular audit) remains in the Library alongside its Git scientific report. It is not duplicated into Git because the existing report and audit preserve the evidence reference and the Library remains the verified byte source.
- Duplicate candidates remain separate unless byte identity is established. Same parsed text or same file size is not treated as a cryptographic duplicate proof.
- No original data asset was deleted or moved. Four dated status records were renamed as historical snapshots; six new current control copies were uploaded, and the corrected V2.0.6 and V2.0.7 control documents were read back and verified.

### Acceptance boundary

The 115-file inventory and disposition work is complete. Text/source migration is complete at the documented destination level. Binary/data byte migration is intentionally not claimed for the 16 unavailable assets; they are preserved in place with explicit status. The Library remains the retained archive and is not retired by this work.


## Final Git integration confirmation — 21 December 2026

- PR #36 merged at `951f913834adffb7422785d240c7273e21b19efc`; it records PRs #34 and #35 and the 17-PR migration history through PR #35.
- PR #37, `V2.0.7: complete Library-to-Git reconciliation`, merged successfully at `3f6180b81ad8089e5ed1fa977cf2c35afc1636f0`.
- All 19 migration PRs #19–#37 are merged. No PR #36 gap exists; it is merged.
- Main now points to `3f6180b81ad8089e5ed1fa977cf2c35afc1636f0`. The recursive tree contains 197 entries, including 142 tracked file blobs.
- Before PR #37 was merged, main was fetched/rechecked and the feature branch compared as 6 commits ahead and 0 behind. No stale-base merge occurred.
- PR #37 changed six documentation/audit files only. No Python tests are claimed; the workflow is path-filtered and the changes do not touch model code.


## Library-side completion update — 21 December 2026

The original 115-file audit scope remains complete. After publishing the migration control copies, the live Library now contains **158 entries: 37 folders and 121 files**. The six additional files are current control/status copies created after the 115-file baseline inventory; they do not change the original audit denominator or its 115/115 path coverage.

Library-side actions completed and read-back verified:

- Renamed the stale V2.0.6 release-completion status to a dated stale snapshot and uploaded the corrected published-release status at the canonical filename.
- Renamed the pre-release progress record and two superseded V2.0.6 development-status records as dated historical snapshots.
- Uploaded a current V2.0.6 status record confirming the published release and preserved scientific baseline.
- Created the Library folder /social dynamics/meta/Git migration and uploaded the final V2.0.7 reconciliation and migration-inventory control copies.
- Preserved the two pre-merge reconciliation/inventory copies as explicitly named snapshots; uploaded final post-merge copies with PR #37 and PR #38 merge details.
- Read back the corrected V2.0.6 release status, current V2.0.6 status, final reconciliation and final migration inventory; headings and expected content were verified.

No original data asset was deleted or moved. Four dated status records were renamed as historical snapshots; six new current control copies were added. All 16 raw-byte-unavailable data assets remain unchanged in the Library.
