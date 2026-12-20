# Library ZIP asset audit — 20 December 2026

**Scope:** Ten ZIP files in the Library inventory.  
**Policy:** Do not add bulk ZIP bundles to ordinary Git history. Prefer release assets or retained archival storage for large evidence packages; preserve manifests, checksums and provenance in Git.

## Materialised and inspected ZIPs

| Library asset | Compressed size | SHA-256 | Members | Uncompressed size | Assessment |
|---|---:|---|---:|---:|---|
| `V2/validation/validation_archive_2026_12_16/Social_Dynamics_Simulation_V2_Validation_Package.zip` | 927,804 B | `cc5366e6a6dfe93d0eaec2ad0b817555576ccc28525e193c5965b77d072038fc` | 30 | 1,481,092 B | Validation bundle: source, protocol, runner, baseline CSV/JSON and 15 plots. Duplicate Library copy has same size but was not materialised; byte identity is unverified. |
| `V2/V2.0.3/Social_Dynamics_V2_0_3_source_package.zip` | 22,685 B | `777fd63d748b1822e72a32efa9283f496169dee2670b1178737a4bb7068857bf` | 7 | 68,546 B | Small historical source package: 4 Python, 2 Markdown, 1 requirements text file. Keep as release/source evidence; do not import ZIP into normal Git. |
| `V2/V2.0.4/Social_Dynamics_V2_0_4_source_package.zip` | 29,876 B | `5467f4e9d1e4a5e0bb0346e4e5a8c222e2ab4ee1bfd3d092ebf438f082b18e23` | 10 | 87,967 B | Canonical V2.0.4 source package hash matches the previously recorded source-package SHA-256. Contains 6 Python, 3 Markdown and requirements text. |
| `V2/V2.0.3/V2_0_3_54_run_verification_evidence.zip` | 179,269 B | `f08901dbd1584758f7f2089a0ae4f7da4b8c0d9819d1187541001ab3e01823e3` | 62 | 621,007 B | Evidence package: annual results, 56 checkpoint JSON files, manifest, report and resume log. Preserve as evidence; not active source. |
| `V2/V2.0.4/V2_0_4_experiment_evidence.zip` | 17,175,329 B | `dc01d9e3518410232bf299d9472f2b8b7dfb8499de2b2fe163d08551ed7c017c` | 3,393 | 166,375,991 B | Large experimental evidence archive, mostly 3,381 JSON checkpoints and 12 CSVs. Do not commit to normal Git. |
| `V2/V2.0.4/V2_0_4_project_management_control_pack.zip` | 11,571 B | `e9e2a830b0aac4ed36b6465daac2e043f09d108258be3e56e6760cfc264981a7` | 12 | 19,450 B | Contains the 12 numbered Markdown control records already migrated to `docs/archive/v2.0.4/project-management/`; the separate decision register is also archived. ZIP is redundant packaging. |
| `V2/V2.0.6/V2_0_6_LONG_HORIZON_STUDY_DATA.zip` | 13,292,892 B | `f6888f34e35d224e1b79958a2ae857f8e0ada25b1476946ba91242a0b094f9dc` | 7 | 18,806,182 B | Long-horizon dataset: compressed annual trajectories, confidence intervals, correlations, run-window summaries and manifest/report. Retain as a release/evidence asset, not ordinary Git. |

## ZIPs not materialised

| Library asset | Listed size | Result |
|---|---:|---|
| `V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_simulation_v1.zip` | 7,560,273 B | Raw-byte materialisation was not authorised by the Library file source. Contents/checksum remain unverified. |
| `V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_corrected_bundle.zip` | 3,502,887 B | Raw-byte materialisation was not authorised by the Library file source. Contents/checksum remain unverified. |
| `V2/V2.0.1/source_bundle_contents/Social_Dynamics_Simulation_V2_Validation_Package.zip` | 927,804 B | Second copy of the validation package; raw-byte materialisation was not authorised. Same file size as the inspected copy, but exact identity is not proven. |

No failed materialisation was retried. No Library ZIP was deleted or modified.

## Storage recommendations

1. **Do not commit ZIPs to normal Git history.** The V2.0.4 experiment archive expands to about 166 MB; the V2.0.6 study archive expands to about 18.8 MB.
2. **Retain the V2.0.4 source package and V2.0.6 study data** as immutable release/evidence assets with checksums. The source package's hash is already known from prior verification.
3. **Avoid retaining duplicate packaging** once byte identity is established; the V2.0.4 control ZIP is redundant because its Markdown records are already individually archived.
4. **Keep the large experiment datasets in a controlled archive or GitHub Release assets** rather than normal source history. The available connector in this workflow has not uploaded release assets.
5. **Keep uninspected ZIPs unresolved** until a safe export route is available. Do not infer their contents from filenames.

## Scope and integrity

- This audit inspected seven of the ten ZIPs; three remain uninspected.
- SHA-256 values were calculated from the materialised raw ZIP bytes.
- ZIP member counts and uncompressed sizes were read from the ZIP central directories; no experiment results were recalculated.
- The audit is a storage/provenance inventory, not scientific revalidation.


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
