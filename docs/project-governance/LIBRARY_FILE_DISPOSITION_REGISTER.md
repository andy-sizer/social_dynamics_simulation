# Library file disposition register — reconciled disposition

**Initial audit:** 20 December 2026  
**Reconciled:** 21 December 2026  
**Source:** ChatGPT Library `/social dynamics`  
**Scope:** All 115 files from the recursive listing. This register records the path-by-path disposition of all 115 Library files. See the final reconciliation addendum below for the live inventory recheck and final retention decisions.

## Interpretation

- **Migrated/consolidated** means a canonical Git document has been created from the source or its substantive content has been consolidated into a canonical record. It does not imply byte-identical content.
- **Same-name counterpart** means a Git path with the same basename exists; source content and provenance still need comparison.
- **Historical/superseded** means the Library record reflects an intermediate status or incident state and must not be copied as current status.
- **Retained in Library** means the original asset remains the preserved byte source; no import, deletion or equivalence claim is made.
- No Library item has been deleted or modified.

## File-level register

| Library path | Type | First-pass disposition |
|---|---|---|
| `/social dynamics/V2/V2.0.4/01_PROJECT_SCOPE_AND_OBJECTIVES.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/02_PROJECT_PLAN_AND_MILESTONES.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/03_REQUIREMENTS_AND_TRACEABILITY.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/04_EXPERIMENT_PROTOCOL.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/05_STATISTICAL_ANALYSIS_PLAN.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/06_RISK_AND_ISSUE_REGISTER.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/07_CHANGE_AND_CONFIGURATION_CONTROL.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/08_TEST_AND_QUALITY_ASSURANCE_PLAN.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/09_RELEASE_ACCEPTANCE_AND_SIGNOFF.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/10_DOCUMENT_REGISTER_AND_PUBLICATION_MAP.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/11_PROVENANCE_AND_EVIDENCE_REGISTER.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/12_OUTSTANDING_ACTIONS_AND_LESSONS_LEARNED.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/annual_results.csv` | text/csv | Not materialised: raw-byte export was not authorised; 335,399 B. Keep as historical data pending safe export and provenance review. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/baseline_manifest.json` | application/json | Not materialised; parsed text exactly matches the other baseline_manifest.json (1,323 characters), but raw-byte identity is unverified. |
| `/social dynamics/V2/baseline_validation/baseline_run_2026_12_16/baseline_manifest.json` | application/json | Materialised and inspected; SHA-256 `a9aca8d1787e4a79e5b8a90d88321da37fdd7ffbb1e36cd8199f538646aca5a6`; valid V2 baseline reproduction manifest. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/baseline_summary.csv` | text/csv | Not materialised; parsed table content exactly matches the other baseline_summary.csv (3,672 characters), but raw-byte identity is unverified. |
| `/social dynamics/V2/baseline_validation/baseline_run_2026_12_16/baseline_summary.csv` | text/csv | Materialised and inspected; SHA-256 `236aa8827d1135a3a34aa459536939c4bb929d484bf8a70ba9588e96c9243aa2`; 1 data row, 76 columns. |
| `/social dynamics/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-18.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-18.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-19.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-19.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/GITHUB_ACTIONS_SMOKE_TEST_STATUS_2026-12-19.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/GITHUB_ACTIONS_SMOKE_TEST_STATUS_2026-12-19.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/GITHUB_CONNECTOR_TEST_REPORT_2026-12-19.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/GITHUB_CONNECTOR_TEST_REPORT_2026-12-19.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/GITHUB_FILE_TRANSFER_PROCEDURE_2026-12-19.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/GITHUB_FILE_TRANSFER_PROCEDURE_2026-12-19.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_simulation_v1.zip` | application/zip | Uninspected: raw-byte materialisation was not authorised; content and checksum remain unknown. Keep in Library archive. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v1.py` | text/x-python | Preserved in `historical-source/v1/hunter_gatherer_v1.py`; archival only, not active implementation. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2.py` | text/x-python | Preserved in `historical-source/v2/hunter_gatherer_v2.py`; archival only, not active implementation. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_corrected.py` | text/x-python | Preserved in `historical-source/v2/hunter_gatherer_v2_corrected.py`; archival only, not active implementation. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_corrected_bundle.zip` | application/zip | Uninspected: raw-byte materialisation was not authorised; content and checksum remain unknown. Keep in Library archive. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_reviewed(1).py` | text/x-python | Preserved in `historical-source/v2/hunter_gatherer_v2_reviewed.py (exact duplicate; alias retained in manifest)`; archival only, not active implementation. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_reviewed.py` | text/x-python | Preserved in `historical-source/v2/hunter_gatherer_v2_reviewed.py`; archival only, not active implementation. |
| `/social dynamics/V2/model/hunter_gatherer_v2_reviewed.py` | text/x-python | Preserved in `historical-source/v2/hunter_gatherer_v2_reviewed.py (exact duplicate; alias retained in manifest)`; archival only, not active implementation. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/inequality_over_generations.png` | image/png | Not materialised; 66,123 B. Historical figure, retain in Library pending safe export and provenance review. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/paired_scenario_differences.csv` | text/csv | Not materialised; 1,452 B. Historical results; content and checksum remain unverified. |
| `/social dynamics/PROJECT_STRUCTURE.md` | text/markdown | Migrated and reconciled as `docs/project-governance/PROJECT_STRUCTURE_AND_DOCUMENT_CONTROL.md`; old Library authority statements corrected. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/README_SENSITIVITY_RUNNER.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/README_SENSITIVITY_RUNNER.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/validation/validation_archive_2026_12_16/README_SENSITIVITY_RUNNER.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/validation/validation_archive_2026_12_16/README_SENSITIVITY_RUNNER.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/README_V2_0_1.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/README_V2_0_1.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.3/README_V2_0_3.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.3/README_V2_0_3.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/README_V2_0_4.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/README_V2_0_4.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/README_V2_corrected.txt` | text/plain | Archived historical snapshot at `docs/archive/library-snapshots/V1/legacy_project_archive/historical_mixed_V1_V2_material/README_V2_corrected.txt`; original Library path recorded and former project title normalised. |
| `/social dynamics/REPOSITORY_ARCHITECTURE.md` | text/markdown | Reconciled into `docs/architecture/REPOSITORY_ARCHITECTURE.md`; key principles retained, repository layout and authority updated. Not byte-identical. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_annual_results.csv` | text/csv | Not materialised; 6,498,762 B. Large historical dataset; do not add to normal Git without provenance and storage review. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_comparisons.csv` | text/csv | Not materialised; 991 B. Historical summary; content and checksum remain unverified. |
| `/social dynamics/V2/results/scenario_comparisons.png` | image/png | Materialised and inspected; SHA-256 `6a4a9010c65e9ab96b8161625e71e53b4d7aac18e356bbfe5281ff13395644b2`; 1,600 × 880 RGBA. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_comparisons.png` | image/png | Not materialised; same listed size as V2/results/scenario_comparisons.png (98,690 B), but exact identity is unverified. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_summary.csv` | text/csv | Not materialised; 5,758 B. Historical summary; content and checksum remain unverified. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL.docx` | application/vnd.openxmlformats-officedocument.wordprocessingml.document | Not materialised; same listed size as the validation-archive DOCX (42,401 B), but exact identity is unverified. Markdown is the preferred master. |
| `/social dynamics/V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.docx` | application/vnd.openxmlformats-officedocument.wordprocessingml.document | Materialised and validated as a DOCX container; SHA-256 `6f151ef748a5bbd8917e47205637ccadd1bb31c8d65e8b19eda1d69e94969712`. Markdown is the preferred master. |
| `/social dynamics/V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/season_level_results.csv` | text/csv | Not materialised; 18,506,083 B. Large historical dataset; do not add to normal Git without provenance and storage review. |
| `/social dynamics/V2/validation/validation_archive_2026_12_16/sensitivity_runner.py` | text/x-python | Preserved in `historical-source/v2.0.1/sensitivity_runner.py (exact duplicate; alias retained in manifest)`; archival only, not active implementation. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/sensitivity_runner.py` | text/x-python | Preserved in `historical-source/v2.0.1/sensitivity_runner.py`; archival only, not active implementation. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/sensitivity_runner_v2_0_1.py` | text/x-python | Preserved in `historical-source/v2.0.1/sensitivity_runner_v2_0_1.py`; archival only, not active implementation. |
| `/social dynamics/meta/SOCIAL_DYNAMICS_RESEARCH_DIRECTION_AND_NEXT_STEPS_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/validation/validation_archive_2026_12_16/Social_Dynamics_Simulation_V2_Validation_Package.zip` | application/zip | Inspected: SHA-256 `cc5366e6a6dfe93d0eaec2ad0b817555576ccc28525e193c5965b77d072038fc`; 30 members, 1,481,092 uncompressed bytes. Duplicate copy is same size but not byte-verified. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/Social_Dynamics_Simulation_V2_Validation_Package.zip` | application/zip | Second copy; same size as inspected validation ZIP, but raw-byte materialisation was not authorised, so exact identity remains unverified. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/social_dynamics_v2_0_1.py` | text/x-python | Preserved in `historical-source/v2.0.1/social_dynamics_v2_0_1.py`; archival only, not active implementation. |
| `/social dynamics/V2/V2.0.3/Social_Dynamics_V2_0_3_source_package.zip` | application/zip | Inspected: SHA-256 `777fd63d748b1822e72a32efa9283f496169dee2670b1178737a4bb7068857bf`; 7 members, 68,546 uncompressed bytes. |
| `/social dynamics/V2/V2.0.4/Social_Dynamics_V2_0_4_source_package.zip` | application/zip | Inspected: SHA-256 `5467f4e9d1e4a5e0bb0346e4e5a8c222e2ab4ee1bfd3d092ebf438f082b18e23`; 10 members, 87,967 uncompressed bytes; matches previously recorded package hash. |
| `/social dynamics/V2/V2.0.3/TEST_REPORT_V2_0_3.md` | text/markdown | Preserved verbatim as a dated historical test-report snapshot in `docs/archive/v2.0.3/`. |
| `/social dynamics/V2/V2.0.4/TEST_REPORT_V2_0_4.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/TEST_REPORT_V2_0_4.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/test_v2_0_1_resource_accounting.py` | text/x-python | Preserved in `historical-source/v2.0.1/tests/test_v2_0_1_resource_accounting.py`; archival only, not active implementation. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_APPROVED_CORRECTION_SCOPE_2026-12-17.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_APPROVED_CORRECTION_SCOPE_2026-12-17.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_ATTACHMENT_AND_STATIC_REVIEW_STATUS_2026-12-17.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_ATTACHMENT_AND_STATIC_REVIEW_STATUS_2026-12-17.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_INSPECTION_AND_IMPLEMENTATION_STATUS_2026-12-17.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_INSPECTION_AND_IMPLEMENTATION_STATUS_2026-12-17.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_2026-12-17.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_2026-12-17.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_UPDATE_2026-12-17.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_UPDATE_2026-12-17.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.3/V2_0_3_54_run_verification_evidence.zip` | application/zip | Inspected: SHA-256 `f08901dbd1584758f7f2089a0ae4f7da4b8c0d9819d1187541001ab3e01823e3`; 62 members, 621,007 uncompressed bytes. |
| `/social dynamics/V2/V2_0_3_RELEASE_RECOVERY_CONTROL_2026-12-18.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2_0_3_RELEASE_RECOVERY_CONTROL_2026-12-18.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.3/V2_0_3_RELEASE_STATUS_2026-12-18.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.3/V2_0_3_RELEASE_STATUS_2026-12-18.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/V2_0_4_ANALYSIS_REPORT.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_ANALYSIS_REPORT.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/V2_0_4_DECISION_REGISTER.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.4/V2_0_4_DOCUMENTATION_AUDIT_2026-12-19.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_DOCUMENTATION_AUDIT_2026-12-19.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/V2_0_4_DOCUMENTATION_PUBLICATION_ADDENDUM_2026-12-18.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_DOCUMENTATION_PUBLICATION_ADDENDUM_2026-12-18.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/V2_0_4_experiment_evidence.zip` | application/zip | Inspected: SHA-256 `dc01d9e3518410232bf299d9472f2b8b7dfb8499de2b2fe163d08551ed7c017c`; 3,393 members, 166,375,991 uncompressed bytes. Do not commit to normal Git. |
| `/social dynamics/V2/V2.0.4/V2_0_4_project_management_control_pack.zip` | application/zip | Inspected: SHA-256 `e9e2a830b0aac4ed36b6465daac2e043f09d108258be3e56e6760cfc264981a7`; 12 Markdown members already archived individually; redundant package. |
| `/social dynamics/V2/V2.0.4/V2_0_4_RELEASE_STATUS_2026-12-18.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_RELEASE_STATUS_2026-12-18.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-18.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-18.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-19.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-19.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.4/V2_0_4_REPOSITORY_RELEASE_STATUS_2026-12-19.md` | text/markdown | Full Library snapshot preserved in `docs/archive/v2.0.4/project-management/V2_0_4_REPOSITORY_RELEASE_STATUS_2026-12-19_LIBRARY_SNAPSHOT.md`; its pending-tag claims are historical and superseded. |
| `/social dynamics/V2/V2.0.5/V2_0_5_PRE_DEVELOPMENT_READINESS.md` | text/markdown | Preserved verbatim as a dated historical snapshot in `docs/archive/v2.0.5/`; readiness/tag-pending statements are superseded. |
| `/social dynamics/V2/V2.0.4/V2_0_5_VERSION_CONTROL_DECISION_2026-12-18.md` | text/markdown | Preserved verbatim as a dated historical snapshot in `docs/archive/v2.0.5/`; its V2.0.4 tag-pending status is superseded. |
| `/social dynamics/V2/V2.0.6/V2_0_6_DEVELOPMENT_STATUS_2026-12-20.md` | text/markdown | Historical status/incident record; superseded by final release state. Preserve only as dated archive if needed; do not use as current status. |
| `/social dynamics/V2/V2.0.6/V2_0_6_DEVELOPMENT_STATUS_UPDATE_2026-12-20.md` | text/markdown | Historical status/incident record; superseded by final release state. Preserve only as dated archive if needed; do not use as current status. |
| `/social dynamics/V2/V2.0.6/V2_0_6_GIT_WORKFLOW_CORRECTION_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.6/V2_0_6_GROUPS_KINSHIP_HOUSEHOLD_EMERGENCE_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.6/V2_0_6_HOUSEHOLD_FAMILY_UNIT_DESIGN_NOTE_2026-12-20.md` | text/markdown | Preserved as a historical source snapshot at `docs/archive/library-snapshots/V2/V2_0_6_HOUSEHOLD_FAMILY_UNIT_DESIGN_NOTE_LIBRARY_SNAPSHOT_2026-12-20.md`; records an earlier household/extended-family-first proposal, later developed/qualified by the group-first conceptual direction in `docs/research-direction/GROUPS_KINSHIP_AND_HOUSEHOLD_EMERGENCE.md`. Neither is an approved implementation specification. |
| `/social dynamics/V2/V2.0.6/V2_0_6_LONG_HORIZON_PAIRED_CONTRASTS.csv` | text/csv | Materialised and inspected; SHA-256 `4ed21eb8cbb20bfe0fde7b61779c7ee9ecdca4dc386249320fd9688d19d9755f`; 126 rows, 9 columns; supports V2.0.6 scientific review. |
| `/social dynamics/V2/V2.0.6/V2_0_6_LONG_HORIZON_SCIENTIFIC_REVIEW_2026-12-20.md` | text/markdown | Git scientific-model counterpart exists; content/provenance equivalence check still required. |
| `/social dynamics/V2/V2.0.6/V2_0_6_LONG_HORIZON_STUDY_ANALYSIS_2026-12-20.md` | text/markdown | Git scientific-model counterpart exists; content/provenance equivalence check still required. |
| `/social dynamics/V2/V2.0.6/V2_0_6_LONG_HORIZON_STUDY_DATA.zip` | application/zip | Inspected: SHA-256 `f6888f34e35d224e1b79958a2ae857f8e0ada25b1476946ba91242a0b094f9dc`; 7 members, 18,806,182 uncompressed bytes. Preserve as study evidence, not normal Git. |
| `/social dynamics/V2/V2.0.6/V2_0_6_PR15_CONFLICT_RECHECK_2026-12-20.md` | text/markdown | Historical status/incident record; superseded by final release state. Preserve only as dated archive if needed; do not use as current status. |
| `/social dynamics/V2/V2.0.6/V2_0_6_PR15_MERGE_COMPLETION_2026-12-20.md` | text/markdown | Historical status/incident record; superseded by final release state. Preserve only as dated archive if needed; do not use as current status. |
| `/social dynamics/V2/V2.0.6/V2_0_6_PR15_MERGE_INVESTIGATION_2026-12-20.md` | text/markdown | Historical status/incident record; superseded by final release state. Preserve only as dated archive if needed; do not use as current status. |
| `/social dynamics/V2/V2.0.6/V2_0_6_PROGRESS_CHECK_2026-12-20.md` | text/markdown | Historical status/incident record; superseded by final release state. Preserve only as dated archive if needed; do not use as current status. |
| `/social dynamics/V2/V2.0.6/V2_0_6_REGULATOR_LEVEL_DESIGN_CONCERN_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.6/V2_0_6_RELEASE_COMPLETION_PROGRESS_2026-12-20.md` | text/markdown | Historical status/incident record; superseded by final release state. Preserve only as dated archive if needed; do not use as current status. |
| `/social dynamics/V2/V2.0.6/V2_0_6_RELEASE_COMPLETION_STATUS_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.6/V2_0_6_RESEARCH_PROGRESS_ADDENDUM_2026-12-20.md` | text/markdown | Substantive evidence overlaps Git scientific-model report/addendum; compare content before deciding whether to archive separately. |
| `/social dynamics/V2/V2.1.0/V2_1_0_INCREMENTAL_GROUP_MODELLING_STRATEGY_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_42_CELL_FACTORIAL_REANALYSIS.csv` | text/csv | Materialised and inspected; SHA-256 `5e85caf16f01275c5591472ea4968b5ba702d0e54e0b6b2eaba46a8ea2dace88`; 12 rows, 7 columns; historical factorial reanalysis. |
| `/social dynamics/V2/validation/V2_ARCHIVE_COMPARISON_AND_TEST_CONFIGURATION_AUDIT_2026-12-17.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/validation/V2_ARCHIVE_COMPARISON_AND_TEST_CONFIGURATION_AUDIT_2026-12-17.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_FOLLOW_ON_AUDIT_2026-12-18.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_FOLLOW_ON_AUDIT_2026-12-18.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2_FOLLOW_ON_STATUS_2026-12-18.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2_FOLLOW_ON_STATUS_2026-12-18.md`; original Library path recorded and former project title normalised. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/v2_food_security.png` | image/png | Not materialised; 37,125 B. Historical figure; retain in Library pending safe export. |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/v2_inequality.png` | image/png | Not materialised; 62,391 B. Historical figure; retain in Library pending safe export. |
| `/social dynamics/V3/doc/00 Document Register/V3-DEC-REG-001_Decision_and_Requirements_Register.md` | text/markdown | Same-name Git file exists at docs/project-governance/V3-DEC-REG-001_Decision_and_Requirements_Register.md; content equivalence not yet verified. |
| `/social dynamics/V3/doc/00 Document Register/V3-DOC-007_Master_Decision_Requirements_Document_Register.md` | text/markdown | Same-name Git file exists at docs/project-governance/V3-DOC-007_Master_Decision_Requirements_Document_Register.md; content equivalence not yet verified. |
| `/social dynamics/V3/design/V3_GEOGRAPHY_TERRAIN_AND_WATER_DESIGN_NOTE_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V3/design/V3_INITIAL_GROUP_COMPOSITION_PARAMETER_NOTE_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V3/design/V3_NEXT_STEPS_AND_DESIGN_SEQUENCE_2026-12-20.md` | text/markdown | Content inspection shows this is a variant copy of the initial group-composition parameter note, not a separate next-steps sequence. Its substantive content is consolidated in `docs/research-direction/INITIAL_GROUP_COMPOSITION_PARAMETERS.md`; the adjacent `V3_INITIAL_GROUP_COMPOSITION_PARAMETER_NOTE_2026-12-20.md` is the matching source record. No separate V3 next-steps plan is inferred from this filename. |
| `/social dynamics/V3/design/V3_RESEARCH_THEME_GROUP_DYNAMICS_AND_STABILITY_2026-12-20.md` | text/markdown | Migrated / consolidated in Git; canonical destination exists (see notes below). |
| `/social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/VALIDATION_REPORT.txt` | text/plain | Archived historical snapshot at `docs/archive/library-snapshots/V1/legacy_project_archive/historical_mixed_V1_V2_material/VALIDATION_REPORT.txt`; original Library path recorded and former project title normalised. |
| `/social dynamics/V2/V2.0.1/source_bundle_contents/ZIP_ARCHIVE_AUDIT_2026-12-17.md` | text/markdown | Archived historical snapshot at `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/ZIP_ARCHIVE_AUDIT_2026-12-17.md`; original Library path recorded and former project title normalised. |

## Immediate priorities

1. Confirm content equivalence for same-name Markdown counterparts, especially architecture and scientific-review records.
2. Review the historical V2.0.6 progress/status records and retain only material not already preserved in final release history.
3. Compare historical Python source to Git tags and release assets.
4. Inspect ZIP manifests and internal file lists before any binary import.
5. Hash duplicate CSV/JSON/PNG/DOCX candidates and distinguish identical copies from different versions.
6. Select a storage strategy for large experiment datasets; avoid putting duplicate ZIP bundles into normal Git history.

## Snapshot facts

- Library listing: 115 files; 151 total entries including folders.
- Git main commit at register creation: `40b95b0342fef414681fd162deea04141377e781`.
- Git tree: 90 tracked blobs.
- No CI claim is made for this register; it is documentation-only.


## Content comparison results — 20 December 2026

Selected same-name comparisons were performed against Library file contents and the corresponding Git files:

- `REPOSITORY_ARCHITECTURE.md`: not identical. The Library copy described the Library as authoritative for project decisions and showed an earlier repository layout. The Git architecture has now been expanded and corrected to make Git canonical and describe the actual repository structure.
- `PROJECT_STRUCTURE.md`: no same-name Git counterpart existed. Its project identity, version separation, V3 document-control and publication principles have been adapted into `docs/project-governance/PROJECT_STRUCTURE_AND_DOCUMENT_CONTROL.md`, with the storage-authority and path map corrected for the Git migration.
- `V2_0_4_REPOSITORY_RELEASE_STATUS_2026-12-19.md`: the Git counterpart was shorter than the Library source. The full Library snapshot is now preserved in the V2.0.4 archive, explicitly marked historical; later release records supersede its pending-tag and pending-branch statements.
- V3 decision and master registers: Git versions are expanded/reconciled versions. The Library versions contain stale statements that the Library remains authoritative; those statements are not restored.
- V2.0.6 long-horizon scientific review: the Git version is substantially expanded. The Library version's key findings are retained within the more detailed Git review; no model change is implied.

These are selected content comparisons, not yet a full line-by-line audit of every Markdown record.


## Additional historical records archived — PR #28

The following source records were preserved verbatim in Git with archive headers identifying them as historical snapshots:

- V2.0.5 pre-development readiness (19 December 2026); its pending tag/branch and readiness statements are superseded by later releases.
- V2.0.5 version-control decision (18 December 2026); preserves the approved freeze/version boundary and the then-current baseline plan, while marking old repository-status claims as historical.
- V2.0.3 test report (18 December 2026); retained as historical verification evidence.

The archive preserves provenance without treating outdated status statements as current.


## Historical Python source archive — PR #29

The 11 Library Python entries were read and compared by exact text. They contain 8 unique source contents:
- 3 identical copies of `hunter_gatherer_v2_reviewed.py`;
- 2 identical copies of `sensitivity_runner.py`;
- 6 other unique source files.

The 8 unique files are preserved under `historical-source/`, with a manifest listing all original Library paths and duplicate aliases. The V2.0.5 and V2.0.6 release trees were inspected: they contain the active unversioned implementation under `implementations/python/`, not these legacy filenames. This is a filename/tree comparison, not a claim that no equivalent code exists in Git history.

No archived file has been promoted to active source or executed in this migration.


## ZIP content/checksum audit — PR #30

Seven of the ten Library ZIP files were materialised and inspected. The audit records SHA-256, member counts and uncompressed sizes in `docs/archive/asset-audits/LIBRARY_ZIP_ASSET_AUDIT_2026-12-20.md`. Three ZIPs could not be materialised from the Library source and remain unresolved; no failed materialisation was retried. Large experiment datasets are not recommended for normal Git history.


## CSV/JSON/image/DOCX audit — PR #31

Six of 19 assets were materialised and checksummed. The remaining 13 were not exportable through the Library raw-byte route; no failed operation was retried. Duplicate manifest/summary files have identical parsed text, but byte identity is not claimed. Full details and hashes are in `docs/archive/asset-audits/LIBRARY_TABULAR_IMAGE_DOCUMENT_AUDIT_2026-12-20.md`.


## Remaining Library text snapshots archived — PR #32

A further 33 Markdown/TXT records have been preserved under `docs/archive/library-snapshots/`, mirroring their original Library subpaths. This completes first-pass migration of the Library's 75 Markdown/TXT files: current canonical/consolidated records are in their controlled locations, and superseded/intermediate records are retained as historical snapshots.

Former project-title wording was normalised in these archival copies in accordance with the current project naming decision. The original Library records remain unchanged.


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


## Live inventory supplement — 28 December 2026

The 115-row table above remains the reconciled record for the 21 December 2026 inventory snapshot. A fresh recursive Library listing on 28 December returned 203 current files in 38 folders. The live listing contains 91 additional paths not covered by the original table; three paths from the original table are no longer present in the current Library listing.

The path-level supplement is maintained in [LIBRARY_MIGRATION_COMPLETION_ADDENDUM_2026-12-28.md](LIBRARY_MIGRATION_COMPLETION_ADDENDUM_2026-12-28.md). Read the two records together: the original table covers the initial 115 paths, and the addendum covers the 91 additional current paths and records the three no-longer-listed paths. The addendum also records same-name Git counterparts, migrated design documents, register consolidations, and proposed archival dispositions.

The expanded inventory is **not yet fully reconciled**. Same-name content comparisons and final review of unique historical/discussion records remain open. No Library item has been deleted or modified.


## 2027-01-02 — V1/V2 repository snapshot retirement

The project owner approved removing earlier version-specific source, tests, release records and copied Library snapshots from the maintained repository tree. This is a Git repository disposition only: the original Library archives have not been deleted, moved or modified. The maintained research/provenance reference is docs/scientific-model/HISTORICAL_EXPLORATORY_RESEARCH_AND_DATASETS.md, which records the principal retained data archive sizes, checksums, inventories, scientific findings and limitations. The current snapshot README now explains this disposition and does not imply that the old snapshot directories remain in the current tree.
