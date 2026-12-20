# ChatGPT Library to Git migration inventory

**Workstream:** V2.0.7  
**Initial audit:** 2026-12-20  
**Final reconciliation:** 2026-12-21  
**Source root:** `/social dynamics` in the ChatGPT Library  
**Target:** `andy-sizer/social_dynamics_simulation`

## Audit snapshot

The Library listing returned **151 entries** beneath the project root: **36 folders and 115 files**. File types: 73 Markdown, 11 Python, 10 ZIP, 10 CSV, 5 PNG, 2 JSON, 2 DOCX and 2 TXT. The collection spans V1, V2 (including V2.0.1, V2.0.3, V2.0.4, V2.0.5, V2.0.6 and V2.1.0 planning), V3 design/documentation, and meta/project-architecture records. It contains both current Markdown documents and historical code, spreadsheets, images, ZIP archives and large result datasets.

The Git repository at the start of this workstream was confirmed at main commit `5f32c1d8ef680013196834907aced7cd614878de`, the V2.0.6 release merge commit. Its existing structure already contains Python source, tests, workflows, benchmarks, V2.0.6 scientific reports, API/testing documentation and repository architecture.

## Disposition rules

| Category | Treatment |
|---|---|
| Current project governance and research direction | Migrate to Git |
| Current V2.0.6 release evidence | Reconcile with verified release state; preserve historical evidence |
| V2.1.0 / group-dynamics design notes | Migrate as provisional research/design documents |
| V3 design notes | Migrate under clearly marked provisional status |
| Existing documents already present in Git | Compare and reconcile; do not duplicate |
| V1 and earlier V2 source/baselines | Preserve as historical immutable material; migrate selectively with provenance |
| Duplicate candidates | Compare hashes/content; retain one canonical copy and record aliases |
| Large ZIPs, CSVs, result sets, images | Catalogue first; decide storage/artifact strategy separately |
| Obsolete progress/status records | Preserve as historical, visibly superseded; do not present as current |

## Priority migration set

The following recent Library records are the first priority because they express current project direction or correct an outdated release status:

- `meta/SOCIAL_DYNAMICS_RESEARCH_DIRECTION_AND_NEXT_STEPS_2026-12-20.md`
- `V2/V2.0.6/V2_0_6_GROUPS_KINSHIP_HOUSEHOLD_EMERGENCE_2026-12-20.md`
- `V2/V2.0.6/V2_0_6_HOUSEHOLD_FAMILY_UNIT_DESIGN_NOTE_2026-12-20.md`
- `V2/V2.0.6/V2_0_6_REGULATOR_LEVEL_DESIGN_CONCERN_2026-12-20.md`
- `V2/V2.1.0/V2_1_0_INCREMENTAL_GROUP_MODELLING_STRATEGY_2026-12-20.md`
- `V3/design/V3_RESEARCH_THEME_GROUP_DYNAMICS_AND_STABILITY_2026-12-20.md`
- `V3/design/V3_GEOGRAPHY_TERRAIN_AND_WATER_DESIGN_NOTE_2026-12-20.md`
- `V3/design/V3_INITIAL_GROUP_COMPOSITION_PARAMETER_NOTE_2026-12-20.md`
- `V3/design/V3_NEXT_STEPS_AND_DESIGN_SEQUENCE_2026-12-20.md`

The V2.0.6 completion status Library record was stale: it said tagging and publication remained pending. The verified release is published as `V2.0.6` and points to the main merge commit above. Git must carry the corrected completion record; the old Library copy must be marked stale or superseded after migration.

## Repository comparison findings

Existing Git content already includes:
- V2.0.6 demographic diagnostics, evidence register, long-horizon report and scientific review;
- V2.0.6 research agenda;
- V2.0.4 and V2.0.5 release documentation;
- repository architecture, API contracts, input validation and regression documentation;
- implementation source, tests, benchmark runner and experiment runner.

These files should be compared against Library equivalents before any replacement. Existing Git documents should not be overwritten merely because a similarly named Library document exists.

## First-pass transfer completed on the V2.0.7 branch

The following canonical Git documents have been created from the corresponding current Library records or consolidated from them:

- `docs/project-governance/DOCUMENTATION_GOVERNANCE.md`
- `docs/project-governance/LIBRARY_MIGRATION_INVENTORY.md`
- `docs/research-direction/SOCIAL_DYNAMICS_RESEARCH_DIRECTION_2026-12-20.md`
- `docs/research-direction/GROUPS_KINSHIP_AND_HOUSEHOLD_EMERGENCE.md`
- `docs/research-direction/V2_1_0_INCREMENTAL_GROUP_MODELLING_STRATEGY.md`
- `docs/research-direction/GROUP_DYNAMICS_AND_STABILITY_RESEARCH_THEME.md`
- `docs/research-direction/GEOGRAPHY_TERRAIN_AND_WATER_DESIGN_NOTE.md`
- `docs/research-direction/INITIAL_GROUP_COMPOSITION_PARAMETERS.md`
- `docs/research-direction/V3_DESIGN_SEQUENCE_CONTEXT.md`
- `docs/release-notes/V2_0_6_RELEASE_COMPLETION_RECORD.md`

The repository `README.md` and `docs/README.md` have also been updated to identify Git as the intended documentation source of truth and link to governance and the migration index.

The release completion record corrects the stale Library pending-release status: V2.0.6 is published and its tag points to the verified main merge commit. Original Library files have not been deleted or modified.

Two additional high-value V3 control records have now been migrated in the follow-on branch:

- `docs/project-governance/V3-DOC-007_Master_Decision_Requirements_Document_Register.md`
- `docs/project-governance/V3-DEC-REG-001_Decision_and_Requirements_Register.md`

Their authority statements have been corrected: Git is now the canonical home for research records and decisions, while the Library is a transitional archive. A dated migration addendum preserves the history of the original Library documents.

## V2.0.4 project-control archive transferred

Thirteen historical Markdown records from the V2.0.4 project-management control pack have been copied into `docs/archive/v2.0.4/project-management/`, preserving their original substantive text and appending a dated archive note. The set includes scope, plan, requirements/traceability, experiment protocol, statistical analysis plan, risk/issues, change/configuration control, QA, release acceptance, document register, provenance/evidence, outstanding actions/lessons, and the V2.0.4 decision register. The archive README explains the historical status and links to current governance.

This archive is intentionally historical: old statements about Library publication or pending release administration must not be interpreted as current status. V2.0.4 remains frozen.

## Known limitations of this first pass

- The audit listing is a metadata inventory; not every file's bytes or content have been inspected.
- Historical and binary materials have not yet been checksum-compared.
- No bulk transfer of the 151 entries has been attempted.
- No Library item has been deleted or modified.
- The priority documents are being transferred selectively first; remaining migration requires further inventory and verification.

## Completion criteria

1. Every Library item has a disposition: migrated, already present, duplicate, archive/catalogue, intentionally excluded, or unresolved.
2. Every migrated text document has a verified Git path and provenance.
3. Binary/data assets have explicit storage decisions and checksums where bytes are available.
4. Duplicate and stale documents are labelled without destroying historical evidence.
5. Git documentation index links to canonical current documents.
6. The migration PR passes checks and is merged.
7. The Library is retained read-only as a transitional archive until the owner approves retirement.

## Status

**In progress.** This file is the initial audit baseline, not a claim of complete migration.


## Verified merge history

- PR #19 merged to main at `124402264d8f40beb84e1371e3eab715e072c984` (first governance and research-document migration).
- PR #20 merged to main at `70e57826bb34fe915f0228caa2049772251fcc82` (V3 master register and decision ledger).
- PR #21, the V2.0.4 historical project-control archive, is merged at `9379b75608d382439193b34490f05a2912214a80`.


## Reconciliation update — 20 December 2026 (after PR #22)

The recursive Library listing has been repeated directly against `/social dynamics`. It returned 151 entries, comprising 36 folders and 115 files, with no pagination remainder. The file-type count remains: 73 Markdown, 11 Python, 10 ZIP, 10 CSV, 5 PNG, 2 JSON, 2 DOCX and 2 TXT.

### Verified Git state

The current repository tree on `main` contains 90 tracked files (124 total tree entries). Main is at `f052a694cb5d536274139c71b3fedd1f3c89916f`. The following migration PRs are all merged:

- PR #19 — initial documentation governance, research direction and corrected V2.0.6 release record; merge `124402264d8f40beb84e1371e3eab715e072c984`.
- PR #20 — V3 master document register and decision/requirements ledger; merge `70e57826bb34fe915f0228caa2049772251fcc82`.
- PR #21 — V2.0.4 historical project-management control archive; merge `9379b75608d382439193b34490f05a2912214a80`.
- PR #22 — migration inventory/progress correction; merged, with current main now at `f052a694cb5d536274139c71b3fedd1f3c89916f`.

The earlier text above describing PR #20 and the archive as a "follow-on branch" is historical sequencing, not current branch state. All four PRs are already in main.

### First-pass disposition by content family

- **Current research and design direction:** canonical Git copies exist under `docs/research-direction/` for the research direction, group/kinship/household emergence, incremental group modelling, group dynamics/stability, initial group composition, geography/terrain/water and V3 design sequence. These are consolidated canonical documents, not necessarily byte-identical copies of every Library note.
- **V3 governance:** the master register and decision/requirements ledger are in `docs/project-governance/`.
- **V2.0.4 project-control pack:** all 13 Markdown control records and an archive index are in `docs/archive/v2.0.4/project-management/`, preserved as historical records.
- **V2.0.6 scientific evidence:** the repository already contains the demographic diagnostics, evidence register, long-horizon study report/addendum and scientific review. These overlap substantively with Library records and require a content-level reconciliation before replacing or duplicating anything.
- **V2.0.6 working status and discussion records:** several Library records remain historical or contain superseded "active development / pending release" statements. The released baseline is V2.0.6; these records must be archived or reconciled, not copied into current-status locations unchanged.
- **V1 and earlier V2 code, packages and validation data:** remain Library-held historical assets. Existing Git source and release tags provide some, but not yet a complete per-file equivalence proof.
- **CSV, JSON, PNG, DOCX, TXT and ZIP assets:** not bulk-imported. Duplicate candidates are visible in the Library tree (including repeated baseline manifests, CSV summaries, validation packages and images); byte-level hashes and archive contents have not yet been compared.

### Outstanding work — not yet complete

1. Produce a path-by-path disposition for all 115 files, identifying the canonical Git path or explicit reason for archival/exclusion.
2. Compare the remaining Markdown records against the 124-file Git tree, including the root architecture documents and V2.0.3/V2.0.4/V2.0.5/V2.0.6 status histories.
3. Compare historical Python files with tagged repository source; retain only material not recoverable from Git history or releases.
4. Inspect ZIP contents and compare repeated CSV/JSON/PNG/DOCX assets by checksum before selecting a storage destination.
5. Resolve the Library-side stale V2.0.6 release-status record. The Git release record is authoritative; no Library write or deletion has been completed.
6. Decide whether large datasets belong in Git, Git LFS, or GitHub release artifacts after measuring size and duplication.

**Current conclusion:** the Git migration has made meaningful progress and all four migration PRs are merged, but the Library is not yet fully reconciled. Do not describe the migration as complete or retire/delete the Library.


## Additional verified migration work — PRs #23 and #24

- PR #23 merged at `eb89a08e44f38c46adb7310f4d010693d121a77c`: corrected migration progress/inventory, recorded PR #22 completion and removed obsolete pending work.
- PR #24 merged at `40b95b0342fef414681fd162deea04141377e781`: added the mandatory Git branch-synchronisation policy and preserved the demographic-regulation level concern as a provisional research note.
- The recursive Git tree contains 124 entries in total, of which 90 are tracked file blobs; the earlier statement that there were 124 tracked blobs was a counting error and is superseded by this correction.
- A first-pass, path-by-path disposition of all 115 Library files is now recorded in `docs/project-governance/LIBRARY_FILE_DISPOSITION_REGISTER.md`. This is not yet content/hash equivalence proof; pending items remain explicitly marked.


## Verified work through PR #26

- PR #25 merged at `d0758f2b49cafe95f7e99464ca5de00fde818e3a`: first-pass path-by-path dispositions for all 115 Library files; corrected the tree count; linked the register.
- PR #26 merged at `43fac089de00dc659552ddb56dfefee011a75065`: reconciled repository architecture and document-control authority, migrated the project-structure rules, preserved the full V2.0.4 19 December repository-status Library snapshot as a historical archive, and refined selected file dispositions.
- Direct content comparisons found that several same-name records are not byte-identical. The Git V3 registers and V2.0.6 scientific review are expanded/reconciled versions; the older Library authority statements are superseded. The repository architecture was expanded to retain the original five principles while reflecting the actual Git structure and Git's canonical authority.
- At main `43fac089de00dc659552ddb56dfefee011a75065`, the recursive Git tree contains 129 entries, including 93 tracked file blobs. This count will change as migration documents are added; it is a snapshot, not a migration completion metric.


## Verified work through PR #27

- PR #27 merged at `a3ff30be10b53f82bec3dfe8a662cf2e95ea29d4`: migration progress record updated through PR #26, including the first-pass file register and current tree count.
- The next archival batch preserves three substantive historical records from V2.0.3 and V2.0.5 verbatim with clear supersession labels.


## Verified work through PR #28

- PR #28 merged at `d1b359aeec46885f46baabe7f30ff89a11a51382`: preserved the V2.0.3 test report and V2.0.5 readiness/version-control decisions as verbatim historical snapshots.
- The next source-archive batch preserves 8 unique Python source contents from 11 Library entries, recording exact duplicate groups and original paths. This work is on the current feature branch and awaits PR review/merge.


## Verified work through PR #29 and ZIP audit preparation

- PR #29 merged at `47bf7c10918dd4e8c3413ea87e7d4c65f3bf7c96`: eight unique historical Python source contents from 11 Library entries were preserved under `historical-source/`; exact duplicate groups and original paths are recorded.
- A ZIP asset audit is now prepared for PR #30. Seven of ten ZIPs were materialised and checksummed; three were not exportable through the Library raw-byte route. No ZIP archive has been added to normal Git history.


## Verified work through PR #30; tabular/image audit prepared

- PR #30 merged at `3dbc279ec77bfd87cfba7ac4a68f864e80be7d13`: seven ZIPs were inspected and checksummed; three were not exportable. ZIPs remain outside normal Git history.
- A tabular/image/DOCX audit is prepared for PR #31. Six of 19 assets were successfully materialised and hashed; 13 were not exportable. Parsed-text comparison identified matching baseline manifest and summary copies, but byte identity is not claimed.


## Verified work through PR #31; all Library text records mapped

- PR #31 merged at `1a66f58d64b6279d80f454dabe81fc8cf06f7778`: six of 19 CSV/JSON/PNG/DOCX assets were checksummed; 13 raw-byte exports were not authorised.
- A further 33 Markdown/TXT records are now preserved under `docs/archive/library-snapshots/`, mirroring their original Library subpaths. Together with the current canonical/consolidated records, all 75 Library Markdown/TXT files now have Git destinations.
- The per-file disposition register has zero Markdown/TXT rows left marked "not yet mapped". Historical snapshots are explicitly labelled; former project-title wording was normalised in the new archival copies. The original Library records remain unchanged.


## Verified work through PR #32

- PR #32 merged at `d2c87fc75a30198634d986551ac5c38ac66b859e`: the remaining 33 Library Markdown/TXT records were preserved as labelled archival snapshots, with original Library-relative paths mirrored and former project-title wording normalised.
- All 75 Markdown/TXT Library files now have canonical/consolidated or archival Git destinations. The original Library records remain unchanged.
- The first-pass disposition register has no remaining Markdown/TXT file marked unmapped. Non-text assets remain subject to the export/checksum limitations recorded in the asset audits.
- Current main tree at the PR #32 merge: 196 entries, including 141 tracked file blobs.


## Final status update — PR #33

- PR #33 merged at `4a8b9f2150580f31e8ad8da89b80fd9147e849d2`, recording that all 75 Markdown/TXT Library files have canonical/consolidated or archival Git destinations.
- The current migration status has been rewritten to remove duplicated progress statements and give one consistent count and one explicit Library-side status.


## Verified work through PR #35

- PR #34 merged at `f9d683bb3ce5fcea5ed64b93d39d745915484389`: consolidated the V2.0.7 status and explicit remaining-work list.
- PR #35 merged at `33fc1e679494d7089f79a37351d0cbb2a8dfeec7`: normalised the former project-title phrase in five archived Python docstrings and updated the archive manifest. No executable logic, RNG calls or model rules changed.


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
