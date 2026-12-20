# V2.0.7 Library-to-Git Migration — Progress Record

**Initial record:** 20 December 2026  
**Final reconciliation:** 21 December 2026  
**Workstream:** V2.0.7 documentation governance and Library migration  
**Status:** Inventory and disposition reconciliation complete. Nineteen migration PRs (#19–#37) are merged. All 115 Library files have a recorded disposition; all 75 Markdown/TXT and 11 Python entries have canonical, consolidated or historical Git destinations. Sixteen raw-byte-unavailable non-text assets are explicitly retained in the Library, not migrated or deleted.

## 1. Verified repository state

- Repository: `andy-sizer/social_dynamics_simulation`
- Default branch: `main`
- Main commit after PR #37: `3f6180b81ad8089e5ed1fa977cf2c35afc1636f0`
- Git tree snapshot: 197 entries, including 142 tracked file blobs.
- V2.0.6 remains frozen. No model source or scientific mechanism changes have been made as part of V2.0.7.

## 2. Completed and merged migration PRs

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
| #33 | Migration status corrected and completion of text migration recorded | `4a8b9f2150580f31e8ad8da89b80fd9147e849d2` |
| #34 | Consolidated V2.0.7 migration status and remaining work | `f9d683bb3ce5fcea5ed64b93d39d745915484389` |
| #35 | Former project title normalised in five archived Python docstrings; no executable logic changed | `33fc1e679494d7089f79a37351d0cbb2a8dfeec7` |
| #36 | Migration status updated through PR #35 | `951f913834adffb7422785d240c7273e21b19efc` |
| #37 | Final 115-file reconciliation and final retention disposition for 16 raw-byte-unavailable assets | `3f6180b81ad8089e5ed1fa977cf2c35afc1636f0` |

All nineteen PRs #19–#37 are merged. The mandatory branch-synchronisation policy is documented and was followed: branches were created from the latest main, and main was fetched/rechecked immediately before merge.

## 3. Complete Library inventory and first-pass disposition

The recursive Library listing returned 151 entries: 36 folders and 115 files.

| File type | Library files | Current Git disposition |
|---|---:|---|
| Markdown | 73 | All have canonical, consolidated or historical-archive destinations |
| TXT | 2 | Both preserved as historical text snapshots |
| Python | 11 | 8 unique source contents archived; exact duplicate groups and original paths recorded |
| ZIP | 10 | 7 inspected/checksummed; 3 could not be exported as raw bytes |
| CSV | 10 | 3 successfully materialised and checksummed; remaining raw exports not available |
| JSON | 2 | 1 materialised; the two manifests have identical parsed text, but byte identity is not claimed |
| PNG | 5 | 1 materialised; duplicate candidate has same size but is not byte-verified |
| DOCX | 2 | 1 materialised and hashed; duplicate copy has same size but is not byte-verified |
| **Total** | **115** | **All 115 have a final recorded disposition** |

The file-by-file register is `docs/project-governance/LIBRARY_FILE_DISPOSITION_REGISTER.md`. It has no remaining Markdown/TXT entries marked "not yet mapped". The final reconciliation confirms path coverage and explicit retention decisions; it does not claim byte equivalence for assets that could not be exported.

## 4. Main content migrated or reconciled

- Documentation governance and Git-as-authoritative-source guidance.
- Current research direction and consolidated group, kinship, household, stability, geography and initial-composition design notes.
- V3 master document register and decision/requirements ledger.
- Mandatory Git branch-synchronisation policy.
- Provisional demographic-regulation level design note.
- Project structure/document control and expanded repository architecture.
- Thirteen V2.0.4 historical project-management control records plus index.
- Historical V2.0.3 and V2.0.5 test/readiness/version-control records.
- Historical V2.0.4 repository status and remaining Library Markdown/TXT records, retained under `docs/archive/library-snapshots/`.
- Eight unique historical Python source files under `historical-source/`, with 11 original Library entries and exact duplicate groups recorded.
- ZIP and tabular/image/document audit reports with SHA-256 values where raw bytes were available.

## 5. Asset audit findings and limitations

- Seven of ten ZIP files were materialised and inspected. The three unexportable files remain unresolved; failed materialisations were not retried.
- Six of 19 CSV/JSON/PNG/DOCX files were materialised and hashed. Thirteen raw-byte exports were not authorised; failed operations were not retried.
- The V2.0.4 experiment ZIP contains 3,393 files and expands to about 166 MB. Large ZIP evidence packages should not be committed to ordinary Git history.
- The V2.0.6 paired-contrast CSV is a useful small reproducibility asset; its raw content is retained in the Library and its SHA-256 is recorded in the asset audit. It has not yet been copied into Git.
- The V2.0.6 study data ZIP remains an evidence asset; preserve it via a controlled archive or release asset rather than normal Git.
- The V2.0.5 and V2.0.6 release trees were inspected. The 11 legacy Python entries contain eight unique contents; the exact legacy filenames are not present in those two release trees. This does not assert that no equivalent logic exists elsewhere in Git history.

## 6. CI and test claims

PRs #19–#33 were documentation/archive/metadata changes. The Python CI workflow is path-filtered, so no Python tests are claimed for these PRs. V2.0.6's separately verified release checks (237 tests, 100% line/branch coverage, compilation and coverage artifact) remain recorded in the V2.0.6 release completion record.

## 7. Library-side status

The Library-side document updates are complete and read-back verified. The original 115-file audit scope remains fully reconciled. The live Library now contains 158 entries: 37 folders and 121 files, including six additional current control copies published after the original inventory.

- The stale V2.0.6 release-completion status was renamed as a dated historical snapshot; a corrected published-release status was uploaded at the canonical filename.
- The pre-release progress record and two superseded V2.0.6 development-status records were renamed as dated historical snapshots.
- A current V2.0.6 status record was uploaded, confirming the published release and protected scientific baseline.
- The Library folder /social dynamics/meta/Git migration was created. The final V2.0.7 reconciliation and migration-inventory records were uploaded there; pre-merge versions remain explicitly labelled snapshots.
- The corrected V2.0.6 release status, current V2.0.6 status, final reconciliation and final inventory were read back and verified.
- No original data asset was deleted or moved. The 16 raw-byte-unavailable assets remain unchanged in the Library.

## 8. Remaining work

No blocking Library-to-Git reconciliation task remains. The 16 raw-byte-unavailable non-text assets have an explicit final disposition: retain unchanged in the Library, with byte-level uncertainty recorded. No failed export operation will be retried as part of this migration.

Optional future work, outside this completed migration, includes deeper comparison of legacy Python files against all Git history if full equivalence proof is required. The Library must not be retired or deleted without a separate explicit decision.

## 9. V2.0.7 release boundary

V2.0.7 is not yet tagged or published. The Library migration and reconciliation acceptance criteria are complete; any V2.0.7 tag or GitHub Release is a separate release decision and has not been performed. V2.0.6 remains unchanged and frozen.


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
- No Library asset is deleted, moved or overwritten by this reconciliation, except for the separately identified stale V2.0.6 completion-status document correction.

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
