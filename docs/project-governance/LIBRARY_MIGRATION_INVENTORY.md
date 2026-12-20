# ChatGPT Library to Git migration inventory

**Workstream:** V2.0.7  
**Audit date:** 2026-12-20  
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
- PR #21 is the V2.0.4 historical project-control archive and is pending review at the time of this inventory update.
