# Library-to-Git reconciliation inventory — 28 December 2026

**Work item:** [Issue #86](https://github.com/andy-sizer/social_dynamics_simulation/issues/86)  
**Branch:** `docs/library-migration-issue-86`  
**Repository comparison baseline:** `main` at `2ee17dfea7c218c44957e63d8bb67f659bcb2a9c`  
**Library scope:** recursive listing of the two project-named roots (`/social dynamics/` and `/Social Dynamics Simulation./`).

## Scope and method

The recursive Library listing returned **231 files** across the whole Library. **214** are under the two project-named roots; **17** are outside those roots and are excluded from this project migration. The previous December 21 inventory covered 115 files under `/social dynamics`; this refreshed inventory is broader and includes later V3 material and the second legacy project-named root.

The repository comparison used the complete recursive Git tree at the baseline above (374 tracked files). The table reports exact basename matches only. A basename match is a **candidate**, not proof of content equivalence or authority. A missing basename is a **gap candidate**, not an automatic instruction to import. Each item still needs a disposition based on content, provenance, current status, duplication, and storage suitability.

The prior migration is substantial and must be preserved: the existing `docs/project-governance/LIBRARY_FILE_DISPOSITION_REGISTER.md` records the earlier 115-file audit; `docs/project-governance/LIBRARY_MIGRATION_INVENTORY.md` records its history; prior PRs #19–#38 migrated selected governance, research and archive material. This refresh reconciles the post-21-December additions and verifies the older register rather than restarting that work.

## Counts

- Total Library files listed: **231**
- Project-root files: **214**
- Files outside the project roots (excluded): **17**
- Exact-basename candidate matches in Git: **75**
- No exact-basename match: **139**
- Text/document files in project roots: **171**
- Other/binary/data/code assets: **43**

## Complete project-root file inventory

| Library path | Format | Bytes | Exact-basename Git candidate(s) | Initial disposition |
|---|---:|---:|---|---|
| /social dynamics/V2/V2.0.4/01_PROJECT_SCOPE_AND_OBJECTIVES.md | markdown | 1615 | `docs/archive/v2.0.4/project-management/01_PROJECT_SCOPE_AND_OBJECTIVES.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/02_PROJECT_PLAN_AND_MILESTONES.md | markdown | 1523 | `docs/archive/v2.0.4/project-management/02_PROJECT_PLAN_AND_MILESTONES.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/03_REQUIREMENTS_AND_TRACEABILITY.md | markdown | 1590 | `docs/archive/v2.0.4/project-management/03_REQUIREMENTS_AND_TRACEABILITY.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/04_EXPERIMENT_PROTOCOL.md | markdown | 1463 | `docs/archive/v2.0.4/project-management/04_EXPERIMENT_PROTOCOL.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/05_STATISTICAL_ANALYSIS_PLAN.md | markdown | 2014 | `docs/archive/v2.0.4/project-management/05_STATISTICAL_ANALYSIS_PLAN.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/06_RISK_AND_ISSUE_REGISTER.md | markdown | 1511 | `docs/archive/v2.0.4/project-management/06_RISK_AND_ISSUE_REGISTER.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/07_CHANGE_AND_CONFIGURATION_CONTROL.md | markdown | 1910 | `docs/archive/v2.0.4/project-management/07_CHANGE_AND_CONFIGURATION_CONTROL.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/08_TEST_AND_QUALITY_ASSURANCE_PLAN.md | markdown | 1705 | `docs/archive/v2.0.4/project-management/08_TEST_AND_QUALITY_ASSURANCE_PLAN.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/09_RELEASE_ACCEPTANCE_AND_SIGNOFF.md | markdown | 1856 | `docs/archive/v2.0.4/project-management/09_RELEASE_ACCEPTANCE_AND_SIGNOFF.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/10_DOCUMENT_REGISTER_AND_PUBLICATION_MAP.md | markdown | 4387 | `docs/archive/v2.0.4/project-management/10_DOCUMENT_REGISTER_AND_PUBLICATION_MAP.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/11_PROVENANCE_AND_EVIDENCE_REGISTER.md | markdown | 2139 | `docs/archive/v2.0.4/project-management/11_PROVENANCE_AND_EVIDENCE_REGISTER.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/12_OUTSTANDING_ACTIONS_AND_LESSONS_LEARNED.md | markdown | 2154 | `docs/archive/v2.0.4/project-management/12_OUTSTANDING_ACTIONS_AND_LESSONS_LEARNED.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/annual_results.csv | csv | 335399 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.1/source_bundle_contents/baseline_manifest.json | application/json | 1323 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/baseline_validation/baseline_run_2026_12_16/baseline_manifest.json | application/json | 1323 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.1/source_bundle_contents/baseline_summary.csv | csv | 3634 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/baseline_validation/baseline_run_2026_12_16/baseline_summary.csv | csv | 3634 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-18.md | markdown | 3735 | `docs/archive/library-snapshots/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-19.md | markdown | 4000 | `docs/archive/library-snapshots/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-19.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/GITHUB_ACTIONS_SMOKE_TEST_STATUS_2026-12-19.md | markdown | 2773 | `docs/archive/library-snapshots/V2/V2.0.4/GITHUB_ACTIONS_SMOKE_TEST_STATUS_2026-12-19.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/06 Releases and Governance/GITHUB_BRANCH_AUDIT_2026-12-21.md | markdown | 3282 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.4/GITHUB_CONNECTOR_TEST_REPORT_2026-12-19.md | markdown | 6251 | `docs/archive/library-snapshots/V2/V2.0.4/GITHUB_CONNECTOR_TEST_REPORT_2026-12-19.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/GITHUB_FILE_TRANSFER_PROCEDURE_2026-12-19.md | markdown | 2784 | `docs/archive/library-snapshots/V2/V2.0.4/GITHUB_FILE_TRANSFER_PROCEDURE_2026-12-19.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/03 Architecture and Modules/GROUP_MODEL_DESIGN_PROPOSAL_2026-12-21.md | markdown | 13524 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_simulation_v1.zip | application/zip | 7560273 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v1.py | x-python | 9198 | `historical-source/v1/hunter_gatherer_v1.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2.py | x-python | 17517 | `historical-source/v2/hunter_gatherer_v2.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_corrected.py | x-python | 26459 | `historical-source/v2/hunter_gatherer_v2_corrected.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_corrected_bundle.zip | application/zip | 3502887 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_reviewed(1).py | x-python | 17982 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_reviewed.py | x-python | 17982 | `historical-source/v2/hunter_gatherer_v2_reviewed.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/model/hunter_gatherer_v2_reviewed.py | x-python | 17982 | `historical-source/v2/hunter_gatherer_v2_reviewed.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/inequality_over_generations.png | image/png | 66123 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V3/doc/06 Releases and Governance/ISSUE43_STATUS_2026-12-21.md | markdown | 4151 | — | No exact basename in main — migration gap candidate |
| /social dynamics/meta/Git migration/LIBRARY_MIGRATION_INVENTORY_FINAL_2026-12-21.md | markdown | 1492 | — | No exact basename in main — migration gap candidate |
| /social dynamics/meta/Git migration/LIBRARY_MIGRATION_INVENTORY_PREMERGE_SNAPSHOT_2026-12-21.md | markdown | 1252 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/paired_scenario_differences.csv | csv | 1452 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V3/doc/06 Releases and Governance/PR42_FRESH_CI_UPDATE_2026-12-21.md | markdown | 1240 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/PR42_GIT_PULL_MERGE_CLARIFICATION_2026-12-21.md | markdown | 1703 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/PR42_PREPARATORY_SYNC_COMPLETION_2026-12-21.md | markdown | 3638 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/PR42_PREPARATORY_SYNC_LIVE_AUDIT_2026-12-21.md | markdown | 2289 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/PR42_PREPARATORY_SYNC_STATUS_2026-12-21.md | markdown | 1842 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/PR42_PYTHON_CI_PUSH_RESULT_2026-12-21.md | markdown | 670 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/03 Architecture and Modules/PRIMATE_COMPARATIVE_SOCIALITY_ADDENDUM_2026-12-21.md | markdown | 10142 | — | No exact basename in main — migration gap candidate |
| /social dynamics/PROJECT_STRUCTURE.md | markdown | 5185 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/PUBLICATION_READINESS_STATUS_2026-12-25.md | markdown | 32140 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/engineering/PYTHON_CODING_STANDARDS.md | markdown | 9041 | `docs/engineering/PYTHON_CODING_STANDARDS.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/README_SENSITIVITY_RUNNER.md | markdown | 1092 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/README_SENSITIVITY_RUNNER.md`<br>`docs/archive/library-snapshots/V2/validation/validation_archive_2026_12_16/README_SENSITIVITY_RUNNER.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/validation/validation_archive_2026_12_16/README_SENSITIVITY_RUNNER.md | markdown | 1092 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/README_SENSITIVITY_RUNNER.md`<br>`docs/archive/library-snapshots/V2/validation/validation_archive_2026_12_16/README_SENSITIVITY_RUNNER.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/README_V2_0_1.md | markdown | 2622 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/README_V2_0_1.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.3/README_V2_0_3.md | markdown | 7647 | `docs/archive/library-snapshots/V2/V2.0.3/README_V2_0_3.md` | Git basename candidate — content/path verification pending |
| /Social Dynamics Simulation./README_V2_0_4.md | markdown | 6259 | `docs/archive/library-snapshots/V2/V2.0.4/README_V2_0_4.md`<br>`docs/release-notes/README_V2_0_4.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/README_V2_0_4.md | markdown | 7012 | `docs/archive/library-snapshots/V2/V2.0.4/README_V2_0_4.md`<br>`docs/release-notes/README_V2_0_4.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/README_V2_corrected.txt | plain | 5767 | `docs/archive/library-snapshots/V1/legacy_project_archive/historical_mixed_V1_V2_material/README_V2_corrected.txt` | Git basename candidate — content/path verification pending |
| /social dynamics/REPOSITORY_ARCHITECTURE.md | markdown | 6110 | `docs/architecture/REPOSITORY_ARCHITECTURE.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_annual_results.csv | csv | 6498762 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_comparisons.csv | csv | 991 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/results/scenario_comparisons.png | image/png | 98690 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_comparisons.png | image/png | 98690 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_summary.csv | csv | 5758 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL.docx | unknown | 42401 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.docx | unknown | 42401 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.md | markdown | 16843 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL.md`<br>`docs/archive/library-snapshots/V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL.md | markdown | 16843 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL.md`<br>`docs/archive/library-snapshots/V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md | markdown | 1778 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md` | Git basename candidate — content/path verification pending |
| /Social Dynamics Simulation./SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md | markdown | 1778 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/00 Document Register/SDS_GROUP_IDENTITY_BOUNDARIES_DISCUSSION_2026-12-23.md | markdown | 2235 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/SDS_GROUP_TRANSITIONS_DISCUSSION_2026-12-23.md | markdown | 2347 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/SDS_INTERGROUP_CULTURAL_TRANSMISSION_DISCUSSION_2026-12-23.md | markdown | 4102 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/SDS_KINSHIP_INTERGENERATIONAL_TRANSMISSION_DISCUSSION_2026-12-23.md | markdown | 3516 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/SDS_SCHEDULER_RESULTS_INTERPRETATION_2026-12-25.md | markdown | 3603 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/SDS_STRESS_TEST_IMPLEMENTATION_STATUS_2026-12-25.md | markdown | 3697 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/SDS_STRESS_TEST_IMPLEMENTATION_STATUS_2026-12-25_UPDATE_01.md | markdown | 5977 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/SDS_STRESS_TEST_IMPLEMENTATION_STATUS_2026-12-25_UPDATE_02.md | markdown | 5697 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/SDS_STRESS_TEST_SCOPE_STATUS_2026-12-25.md | markdown | 2223 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/season_level_results.csv | csv | 18506083 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/validation/validation_archive_2026_12_16/sensitivity_runner.py | x-python | 10752 | `historical-source/v2.0.1/sensitivity_runner.py`<br>`implementations/python/src/sensitivity_runner.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/sensitivity_runner.py | x-python | 10752 | `historical-source/v2.0.1/sensitivity_runner.py`<br>`implementations/python/src/sensitivity_runner.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/sensitivity_runner_v2_0_1.py | x-python | 10773 | `historical-source/v2.0.1/sensitivity_runner_v2_0_1.py` | Git basename candidate — content/path verification pending |
| /social dynamics/meta/SOCIAL_DYNAMICS_RESEARCH_DIRECTION_AND_NEXT_STEPS_2026-12-20.md | markdown | 8450 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/validation/validation_archive_2026_12_16/Social_Dynamics_Simulation_V2_Validation_Package.zip | application/zip | 927804 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.1/source_bundle_contents/Social_Dynamics_Simulation_V2_Validation_Package.zip | application/zip | 927804 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.1/source_bundle_contents/social_dynamics_v2_0_1.py | x-python | 19088 | `historical-source/v2.0.1/social_dynamics_v2_0_1.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.3/Social_Dynamics_V2_0_3_source_package.zip | application/zip | 22685 | — | Asset — separate storage/provenance decision required |
| /Social Dynamics Simulation./Social_Dynamics_V2_0_4_native_repository_files.tar.gz | application/x-tar | 24638 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.4/Social_Dynamics_V2_0_4_source_package.zip | application/zip | 29876 | — | Asset — separate storage/provenance decision required |
| /Social Dynamics Simulation./Social_Dynamics_V2_0_4_source_package.zip | application/zip | 29876 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V3/doc/03 Architecture and Modules/SOCIAL_GROUP_DISCUSSION_SUMMARY_2026-12-21.md | markdown | 6439 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.3/TEST_REPORT_V2_0_3.md | markdown | 5011 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.4/TEST_REPORT_V2_0_4.md | markdown | 2521 | `docs/archive/library-snapshots/V2/V2.0.4/TEST_REPORT_V2_0_4.md`<br>`docs/release-notes/TEST_REPORT_V2_0_4.md` | Git basename candidate — content/path verification pending |
| /Social Dynamics Simulation./TEST_REPORT_V2_0_4.md | markdown | 2521 | `docs/archive/library-snapshots/V2/V2.0.4/TEST_REPORT_V2_0_4.md`<br>`docs/release-notes/TEST_REPORT_V2_0_4.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/test_v2_0_1_resource_accounting.py | x-python | 5101 | `historical-source/v2.0.1/tests/test_v2_0_1_resource_accounting.py` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_APPROVED_CORRECTION_SCOPE_2026-12-17.md | markdown | 6373 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_APPROVED_CORRECTION_SCOPE_2026-12-17.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_ATTACHMENT_AND_STATIC_REVIEW_STATUS_2026-12-17.md | markdown | 3582 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_ATTACHMENT_AND_STATIC_REVIEW_STATUS_2026-12-17.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_INSPECTION_AND_IMPLEMENTATION_STATUS_2026-12-17.md | markdown | 6701 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_INSPECTION_AND_IMPLEMENTATION_STATUS_2026-12-17.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_2026-12-17.md | markdown | 2530 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_2026-12-17.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_UPDATE_2026-12-17.md | markdown | 3427 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_UPDATE_2026-12-17.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.3/V2_0_3_54_run_verification_evidence.zip | application/zip | 179269 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2_0_3_RELEASE_RECOVERY_CONTROL_2026-12-18.md | markdown | 5258 | `docs/archive/library-snapshots/V2/V2_0_3_RELEASE_RECOVERY_CONTROL_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.3/V2_0_3_RELEASE_STATUS_2026-12-18.md | markdown | 3249 | `docs/archive/library-snapshots/V2/V2.0.3/V2_0_3_RELEASE_STATUS_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/V2_0_4_ANALYSIS_REPORT.md | markdown | 10502 | `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_ANALYSIS_REPORT.md`<br>`docs/release-notes/V2_0_4_ANALYSIS_REPORT.md` | Git basename candidate — content/path verification pending |
| /Social Dynamics Simulation./V2_0_4_ANALYSIS_REPORT.md | markdown | 10502 | `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_ANALYSIS_REPORT.md`<br>`docs/release-notes/V2_0_4_ANALYSIS_REPORT.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/V2_0_4_DECISION_REGISTER.md | markdown | 3070 | `docs/archive/v2.0.4/project-management/V2_0_4_DECISION_REGISTER.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/V2_0_4_DOCUMENTATION_AUDIT_2026-12-19.md | markdown | 13056 | `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_DOCUMENTATION_AUDIT_2026-12-19.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/V2_0_4_DOCUMENTATION_PUBLICATION_ADDENDUM_2026-12-18.md | markdown | 2034 | `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_DOCUMENTATION_PUBLICATION_ADDENDUM_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /Social Dynamics Simulation./V2_0_4_experiment_evidence.zip | application/zip | 17175329 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.4/V2_0_4_experiment_evidence.zip | application/zip | 17175329 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.4/V2_0_4_project_management_control_pack.zip | application/zip | 11571 | — | Asset — separate storage/provenance decision required |
| /Social Dynamics Simulation./V2_0_4_project_management_control_pack.zip | application/zip | 11571 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.4/V2_0_4_RELEASE_STATUS_2026-12-18.md | markdown | 2716 | `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_RELEASE_STATUS_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /Social Dynamics Simulation./V2_0_4_RELEASE_STATUS_2026-12-18.md | markdown | 2716 | `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_RELEASE_STATUS_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-18.md | markdown | 3117 | `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-19.md | markdown | 3804 | `docs/archive/library-snapshots/V2/V2.0.4/V2_0_4_REPOSITORY_BASELINE_EXECUTION_STATUS_2026-12-19.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.4/V2_0_4_REPOSITORY_RELEASE_STATUS_2026-12-19.md | markdown | 5730 | `docs/release-notes/V2_0_4_REPOSITORY_RELEASE_STATUS_2026-12-19.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.5/V2_0_5_PRE_DEVELOPMENT_READINESS.md | markdown | 7736 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.4/V2_0_5_VERSION_CONTROL_DECISION_2026-12-18.md | markdown | 5397 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_CURRENT_STATUS_2026-12-21.md | markdown | 2239 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_DEVELOPMENT_STATUS_HISTORICAL_SNAPSHOT_2026-12-20.md | markdown | 7875 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_DEVELOPMENT_STATUS_UPDATE_HISTORICAL_SNAPSHOT_2026-12-20.md | markdown | 3029 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_GIT_WORKFLOW_CORRECTION_2026-12-20.md | markdown | 3437 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_GROUPS_KINSHIP_HOUSEHOLD_EMERGENCE_2026-12-20.md | markdown | 5446 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_HOUSEHOLD_FAMILY_UNIT_DESIGN_NOTE_2026-12-20.md | markdown | 2641 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_LONG_HORIZON_PAIRED_CONTRASTS.csv | csv | 19557 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.6/V2_0_6_LONG_HORIZON_SCIENTIFIC_REVIEW_2026-12-20.md | markdown | 7193 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_LONG_HORIZON_STUDY_ANALYSIS_2026-12-20.md | markdown | 12299 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_LONG_HORIZON_STUDY_DATA.zip | application/zip | 13292892 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.6/V2_0_6_PR15_CONFLICT_RECHECK_2026-12-20.md | markdown | 2098 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_PR15_MERGE_COMPLETION_2026-12-20.md | markdown | 2405 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_PR15_MERGE_INVESTIGATION_2026-12-20.md | markdown | 3109 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_PROGRESS_CHECK_2026-12-20.md | markdown | 2530 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_REGULATOR_LEVEL_DESIGN_CONCERN_2026-12-20.md | markdown | 3354 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_RELEASE_COMPLETION_PROGRESS_PRE_RELEASE_SNAPSHOT_2026-12-20.md | markdown | 2704 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_RELEASE_COMPLETION_STATUS_2026-12-20.md | markdown | 1504 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_RELEASE_COMPLETION_STATUS_STALE_SNAPSHOT_2026-12-20.md | markdown | 1488 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.0.6/V2_0_6_RESEARCH_PROGRESS_ADDENDUM_2026-12-20.md | markdown | 6476 | — | No exact basename in main — migration gap candidate |
| /social dynamics/meta/Git migration/V2_0_7_FINAL_RECONCILIATION_2026-12-21.md | markdown | 4053 | `docs/project-governance/V2_0_7_FINAL_RECONCILIATION_2026-12-21.md` | Git basename candidate — content/path verification pending |
| /social dynamics/meta/Git migration/V2_0_7_FINAL_RECONCILIATION_PREMERGE_SNAPSHOT_2026-12-21.md | markdown | 3747 | — | No exact basename in main — migration gap candidate |
| /social dynamics/meta/Git migration/V2_0_7_RELEASE_READINESS_STATUS_2026-12-21.md | markdown | 2218 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V2/V2.1.0/V2_1_0_INCREMENTAL_GROUP_MODELLING_STRATEGY_2026-12-20.md | markdown | 3297 | — | No exact basename in main — migration gap candidate |
| /Social Dynamics Simulation./V2_42_CELL_FACTORIAL_REANALYSIS.csv | csv | 1577 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/V2.0.1/source_bundle_contents/V2_42_CELL_FACTORIAL_REANALYSIS.csv | csv | 1577 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V2/validation/V2_ARCHIVE_COMPARISON_AND_TEST_CONFIGURATION_AUDIT_2026-12-17.md | markdown | 7169 | `docs/archive/library-snapshots/V2/validation/V2_ARCHIVE_COMPARISON_AND_TEST_CONFIGURATION_AUDIT_2026-12-17.md` | Git basename candidate — content/path verification pending |
| /Social Dynamics Simulation./V2_FOLLOW_ON_AUDIT_2026-12-18.md | markdown | 8369 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_FOLLOW_ON_AUDIT_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/V2_FOLLOW_ON_AUDIT_2026-12-18.md | markdown | 8369 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/V2_FOLLOW_ON_AUDIT_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2_FOLLOW_ON_STATUS_2026-12-18.md | markdown | 2317 | `docs/archive/library-snapshots/V2/V2_FOLLOW_ON_STATUS_2026-12-18.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/v2_food_security.png | image/png | 37125 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/v2_inequality.png | image/png | 62391 | — | Asset — separate storage/provenance decision required |
| /social dynamics/V3/doc/00 Document Register/V3-DEC-REG-001_Decision_and_Requirements_Register.md | markdown | 18134 | `docs/project-governance/V3-DEC-REG-001_Decision_and_Requirements_Register.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/00 Document Register/V3-DEC-REG-001_H0_SYNC_AMENDMENT_2026-12-22.md | markdown | 1163 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3-DEC-REG-001_SCIENTIFIC_CLOSEOUT_AMENDMENT_2026-12-22.md | markdown | 2789 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3-DOC-007_API06_AMENDMENT_2026-12-21.md | markdown | 1623 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3-DOC-007_H0_SYNC_AMENDMENT_2026-12-22.md | markdown | 2033 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3-DOC-007_Master_Decision_Requirements_Document_Register.md | markdown | 52309 | `docs/project-governance/V3-DOC-007_Master_Decision_Requirements_Document_Register.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/00 Document Register/V3-DOC-007_SCIENTIFIC_CLOSEOUT_AMENDMENT_2026-12-22.md | markdown | 3285 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/V3_0_1_BRANCH_GOVERNANCE_DECISION_2026-12-21.md | markdown | 3912 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/V3_0_1_BRANCH_SYNC_WORKFLOW_AND_ISSUE_43_2026-12-21.md | markdown | 2336 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/V3_0_1_PR41_MERGE_AND_PR42_INTEGRATION_REVIEW_2026-12-21.md | markdown | 5028 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/V3_0_1_SCIENTIFIC_CONCLUSION_DRAFT_2026-12-22.md | markdown | 7604 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_FIXED_STEP_PROTOTYPE_PROGRESS_2026-12-23.md | markdown | 2120 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_MAIN_RECONCILIATION_AND_V3_0_3_BRANCH_PLAN_2026-12-25.md | markdown | 8414 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/03 Architecture and Modules/V3_0_2_MULTILEVEL_MULTITIMESCALE_ARCHITECTURE_RESEARCH_AGENDA_001.md | markdown | 8865 | `docs/architecture/V3_0_2_MULTILEVEL_MULTITIMESCALE_ARCHITECTURE_RESEARCH_AGENDA_001.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_MULTILEVEL_MULTITIMESCALE_COMPARATIVE_REVIEW_001.md | markdown | 15676 | `docs/architecture/V3_0_2_MULTILEVEL_MULTITIMESCALE_COMPARATIVE_REVIEW_001.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_POST_RECONCILIATION_CI_VERIFICATION_2026-12-25.md | markdown | 2723 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_PR54_SIMPY_MERGE_AMENDMENT_2026-12-25.md | markdown | 3521 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_BENCHMARK_MEASUREMENT_REVISION_2026-12-25.md | markdown | 2213 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_COMPARATIVE_BENCHMARK_NEXT_STEPS_2026-12-25.md | markdown | 3914 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_COMPARATIVE_BENCHMARK_PR_STATUS_2026-12-25.md | markdown | 4268 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_EXPERIMENT_CONFIRMATION_2026-12-23.md | markdown | 2686 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_EXPERIMENT_PROGRESS_2026-12-23.md | markdown | 8674 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_PROTOTYPE_EXPERIMENT_LIBRARY_AMENDMENT_2026-12-23.md | markdown | 3153 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_PROTOTYPE_EXPERIMENT_PROTOCOL_001.md | markdown | 7837 | `docs/architecture/V3_0_2_SCHEDULER_PROTOTYPE_EXPERIMENT_PROTOCOL_001.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_PROTOTYPE_PROGRESS_2026-12-23.md | markdown | 3210 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_SCALING_IMPLEMENTATION_STATUS_2026-12-25.md | markdown | 3247 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_SCALING_STATUS_ADDENDUM_2026-12-25.md | markdown | 2052 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SCHEDULER_SCENARIO_SEMANTIC_REVIEW_001.md | markdown | 9503 | `docs/architecture/V3_0_2_SCHEDULER_SCENARIO_SEMANTIC_REVIEW_001.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_LIBRARY_STATUS_2026-12-23.md | markdown | 3335 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_2_TIME_ADVANCEMENT_IMPLEMENTATION_COMPARISON_LIBRARY_STATUS_2026-12-23.md | markdown | 17373 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_0_3_SCHEDULER_RUNTIME_CONTROL_SCOPE_RECOMMENDATION_2026-12-25.md | markdown | 7345 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_API06_LIBRARY_UPDATE_STATUS_2026-12-21.md | markdown | 2112 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_GEO_ARCH_REGISTER_AMENDMENT_2026-12-28.md | markdown | 2616 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_GEO_AUDIT_WORKFLOW_CORRECTION_AMENDMENT_2026-12-28(1).md | markdown | 4448 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_GEO_AUDIT_WORKFLOW_CORRECTION_AMENDMENT_2026-12-28.md | markdown | 3959 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_GEO_COMPAT_REGISTER_AMENDMENT_2026-12-28.md | markdown | 2442 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_GEO_COMPAT_RESULTS_REGISTER_AMENDMENT_2026-12-28.md | markdown | 2101 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_GEO_REPO_REGISTER_AMENDMENT_2026-12-28.md | markdown | 1267 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/02 Preparatory Design/V3_GEO_REPOSITORY_COMPATIBILITY_REVIEW_001.md | markdown | 5384 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_GEO_SCHEMA_REGISTER_AMENDMENT_2026-12-28.md | markdown | 1903 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_GEO_TECH_REGISTER_AMENDMENT_2026-12-28.md | markdown | 1390 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/02 Preparatory Design/V3_GEOGRAPHY_CANONICAL_WORLD_SCHEMA_AND_STAGE_A_DESIGN_001.md | markdown | 21851 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/02 Preparatory Design/V3_GEOGRAPHY_COMPATIBILITY_SPIKE_REPORT_001.md | markdown | 5554 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/02 Preparatory Design/V3_GEOGRAPHY_COMPATIBILITY_SPIKE_RESULTS_ADDENDUM_001.md | markdown | 3135 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/02 Preparatory Design/V3_GEOGRAPHY_ENVIRONMENT_ARCHITECTURE_DESIGN_001.md | markdown | 17296 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/02 Preparatory Design/V3_GEOGRAPHY_PYTHON_TECHNOLOGY_EVALUATION_001.md | markdown | 8976 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/design/V3_GEOGRAPHY_TERRAIN_AND_WATER_DESIGN_NOTE_2026-12-20.md | markdown | 3380 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/design/V3_INITIAL_GROUP_COMPOSITION_PARAMETER_NOTE_2026-12-20.md | markdown | 2264 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/V3_LIGHTWEIGHT_GIT_WORKFLOW_CLARIFICATION_2026-12-21.md | markdown | 2533 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/06 Releases and Governance/V3_LIGHTWEIGHT_ISSUE_HANDLING_POLICY_2026-12-21.md | markdown | 3922 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/design/V3_NEXT_STEPS_AND_DESIGN_SEQUENCE_2026-12-20.md | markdown | 2264 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_ORG_004_REGISTER_AMENDMENT_2026-12-21.md | markdown | 3438 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PHASE_1_AFFILIATION_HARNESS_POST_CI_2026-12-21.md | markdown | 3167 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PHASE_1_AFFILIATION_HARNESS_STATUS_2026-12-21.md | markdown | 3006 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PHASE_1_FINAL_STATUS_2026-12-21.md | markdown | 3679 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PHASE_1_POST_CI_STATUS_2026-12-21.md | markdown | 1792 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PHASE_1_STATUS_SNAPSHOT_2026-12-21.md | markdown | 3389 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PHASE_1_SYNTHETIC_COUNTEREXAMPLES_FINAL_2026-12-21.md | markdown | 4934 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PHASE_2_TYPED_INTERACTION_EVIDENCE_STATUS_2026-12-21.md | markdown | 3254 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PHASE_2_WORKPLAN_STATUS_2026-12-21.md | markdown | 2986 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/00 Document Register/V3_PR51_AND_LIBRARY_RECOVERY_STATUS_2026-12-22.md | markdown | 17122 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V3/doc/03 Architecture and Modules/V3_RELATIONSHIP_EPISODE_API_CONTRACT_001.md | markdown | 4527 | `docs/api-contracts/V3_RELATIONSHIP_EPISODE_API_CONTRACT_001.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/02 Preparatory Design/V3_RELATIONSHIP_EPISODE_DESIGN_001.md | markdown | 2920 | `docs/research-direction/V3_RELATIONSHIP_EPISODE_DESIGN_001.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/doc/05 Validation and Testing/V3_RELATIONSHIP_EPISODE_TEST_MATRIX_001.md | markdown | 2577 | `docs/testing/V3_RELATIONSHIP_EPISODE_TEST_MATRIX_001.md` | Git basename candidate — content/path verification pending |
| /social dynamics/V3/design/V3_RESEARCH_THEME_GROUP_DYNAMICS_AND_STABILITY_2026-12-20.md | markdown | 3895 | — | No exact basename in main — migration gap candidate |
| /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/VALIDATION_REPORT.txt | plain | 840 | `docs/archive/library-snapshots/V1/legacy_project_archive/historical_mixed_V1_V2_material/VALIDATION_REPORT.txt` | Git basename candidate — content/path verification pending |
| /social dynamics/V2/V2.0.1/source_bundle_contents/ZIP_ARCHIVE_AUDIT_2026-12-17.md | markdown | 2926 | `docs/archive/library-snapshots/V2/V2.0.1/source_bundle_contents/ZIP_ARCHIVE_AUDIT_2026-12-17.md` | Git basename candidate — content/path verification pending |

## Exclusions

Files outside the two named project roots are excluded from this project migration and are not to be modified as part of Issue #86. This includes personal/health materials and unrelated uploads.

## Required next validation

1. Compare all exact-basename candidates at content level; where the Git path is under `docs/archive/`, confirm that archival status is correct and no active canonical copy is missing.
2. Read all no-match Markdown/text items and classify them as current authoritative, provisional, historical, superseded, duplicate, or excluded.
3. Prioritise recent V3 design, scientific, governance and PR-status records, especially material dated 23–28 December 2026.
4. Resolve the duplicate/stale pair of `V3_GEO_AUDIT_WORKFLOW_CORRECTION_AMENDMENT_2026-12-28` Library records without deleting either source.
5. Catalogue binary/data/code assets separately. Do not import large datasets or ZIPs into ordinary Git without an explicit storage decision and provenance checks.
6. Update the canonical file-disposition register and document indexes only after each disposition is verified.
7. Produce a validation report and review-ready PR. Do not merge without explicit approval; do not delete Library records.

## Current status

**Inventory refresh complete; item-level reconciliation in progress.** No claim is made that all 214 project-root files are migrated or that exact-basename candidates are content-verified. No Library files have been deleted or modified.


## Reconciliation progress — 28 December 2026 (continued)

The following content-level checks and dispositions have now been completed:

| Library item | Verified Git disposition | Notes |
|---|---|---|
| `V3_GEO_AUDIT_WORKFLOW_CORRECTION_AMENDMENT_2026-12-28(1).md` (4,448 bytes) | Migrated to `docs/project-governance/register-amendments/V3_GEO_AUDIT_WORKFLOW_CORRECTION_AMENDMENT_2026-12-28.md` | The latest copy records the completed corrective CI run, PR #85 merge into PR #84, and the continuing NOT CLEARED licence-audit status. GitHub read-back is required/recorded separately. |
| `V3_GEO_AUDIT_WORKFLOW_CORRECTION_AMENDMENT_2026-12-28.md` (3,959 bytes) | Superseded historical intermediate; do not migrate as current | Its earlier status says CI was still in progress and PR #85 had not yet been merged. Retain as provenance; no deletion. |
| Library `V3-DEC-REG-001_Decision_and_Requirements_Register.md` (version 1.2, issue date 28 Dec) | Superseded by the substantially later Git-controlled register | The Git branch contains the canonical register at version 4.9, 168,415 characters, with a later 27 Dec issue date and extensive intervening decision history. Do not replace it with the older Library snapshot. The Library snapshot's claim that the Project Library remains authoritative is stale and contradicted by the later Git source-of-truth policy. |
| Library `V3-DOC-007_Master_Decision_Requirements_Document_Register.md` (version 23; 52,309 bytes) | Superseded by the substantially later Git-controlled master register | The Git branch version is materially longer and contains later sections/status; it is already the controlled source. Do not replace it with the Library snapshot. |
| Existing `LIBRARY_FILE_DISPOSITION_REGISTER.md` | Retain as historical audit evidence; reconcile rather than overwrite | It covers the earlier 115-file scope (21 Dec). This refreshed inventory covers 214 project-root files and must become the current reconciliation record after remaining dispositions are completed. |

The correction amendment was committed on this migration branch in commit `0abd439e7dd9845ca0a836a1c2e745f37665e0fc`. This is a migration-branch commit only; it has not been merged to `main`.

The two Library correction-amendment records are not equivalent versions: the suffixed `(1)` file is the later, corrected record. Both originals remain untouched in the Library.

**Updated status:** one additional authoritative document migrated; one intermediate amendment classified as superseded; two Library register snapshots confirmed stale against later Git-controlled versions. The broader 214-item reconciliation remains in progress.


## Reconciliation progress — V3 group research records (28 December 2026)

Seven Library records concerning V3 social-group foundations and related research have been migrated to `docs/research-direction/` and preserved with their original status qualifications:

- `GROUP_MODEL_DESIGN_PROPOSAL_2026-12-21.md` — design proposal; not an approved implementation specification.
- `PRIMATE_COMPARATIVE_SOCIALITY_ADDENDUM_2026-12-21.md` — comparative design addendum; not an approved implementation specification.
- `SOCIAL_GROUP_DISCUSSION_SUMMARY_2026-12-21.md` — concise discussion record; records the user's endorsement of the conceptual direction but explicitly does not freeze schemas or implementation details.
- `SDS_GROUP_IDENTITY_BOUNDARIES_DISCUSSION_2026-12-23.md` — conceptual examination only; no ontology, membership rule or mechanism approved.
- `SDS_GROUP_TRANSITIONS_DISCUSSION_2026-12-23.md` — conceptual examination only; no lifecycle or transition mechanism approved.
- `SDS_INTERGROUP_CULTURAL_TRANSMISSION_DISCUSSION_2026-12-23.md` — discussion record; status remains as stated in the source.
- `SDS_KINSHIP_INTERGENERATIONAL_TRANSMISSION_DISCUSSION_2026-12-23.md` — discussion record; status remains as stated in the source.

These documents were copied from their Library source contents without elevating proposals or discussion findings into implementation authority. Each creation returned a Git commit SHA; read-back validation is the next check. No Library originals were changed or deleted.


## Reconciliation progress — scheduler and research record comparison (28 December 2026)

Content/path comparison has confirmed that the following Library records already have substantially expanded or consolidated counterparts on this migration branch. They are therefore **not copied again**:

| Library record | Existing Git-controlled counterpart | Disposition |
|---|---|---|
| `V3_0_2_SCHEDULER_SCENARIO_SEMANTIC_REVIEW_001.md` | `docs/architecture/V3_0_2_SCHEDULER_SCENARIO_SEMANTIC_REVIEW_001.md` (32,193 chars) | Consolidated/expanded counterpart already present; Library version is an earlier 23 Dec review. |
| `V3_0_2_MULTILEVEL_MULTITIMESCALE_COMPARATIVE_REVIEW_001.md` | `docs/architecture/V3_0_2_MULTILEVEL_MULTITIMESCALE_COMPARATIVE_REVIEW_001.md` (30,269 chars) | Consolidated/expanded counterpart already present; preserve Library copy as historical source. |
| `V3_0_2_SCHEDULER_PROTOTYPE_EXPERIMENT_PROTOCOL_001.md` | `docs/architecture/V3_0_2_SCHEDULER_PROTOTYPE_EXPERIMENT_PROTOCOL_001.md` (8,533 chars) | Current Git-controlled protocol already present; no duplicate import. |
| `V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_001.md` | `docs/architecture/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_001.md` (9,763 chars) | Consolidated technical synthesis already present. |
| `V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_EXPLAINED.md` | `docs/public/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_EXPLAINED.md` (3,894 chars) | Public-facing companion already present. |
| `PUBLICATION_READINESS_STATUS_2026-12-25.md` | `docs/project-governance/PUBLICATION_READINESS_AUDIT_2026-12-25.md` (34,603 chars) | The Library file is a dated operational status snapshot; the Git audit is the controlled audit record with a longer consolidated history. Do not import as a competing audit. |
| `V3_0_1_SCIENTIFIC_CONCLUSION_DRAFT_2026-12-22.md` | `docs/release/V3_0_1_SCIENTIFIC_FINDINGS_CONCLUSIONS_LIMITATIONS_001.md` (26,362 chars) | The Library draft explicitly points to this canonical full document; treat the draft as a historical review aid, not a missing authoritative file. |
| `V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_LIBRARY_STATUS_2026-12-23.md` | The technical synthesis, public explanation and their register references listed above | Transitional Library-upload status note; its stated Git records are already present and the status note is superseded. |

The Git counterpart checks were performed against the migration branch. These are disposition decisions based on the actual corresponding Git files, not basename matches alone. Historical Library source records remain untouched.

**Updated status:** eight additional Library records resolved without duplicate copying; five current/consolidated Git counterparts confirmed, plus three Library-only draft/status snapshots classified as superseded or transitional. No claim is made that all scheduler-related records are reconciled; the remaining benchmark status notes and PR chronology still require review.


## Reconciliation progress — relationship episode and V1 archive checks (28 December 2026)

Three additional Library documents have confirmed Git counterparts with near-identical content and the same substantive contract/design/test status; they were not copied again:

- `V3_RELATIONSHIP_EPISODE_API_CONTRACT_001.md` → `docs/api-contracts/V3_RELATIONSHIP_EPISODE_API_CONTRACT_001.md`
- `V3_RELATIONSHIP_EPISODE_DESIGN_001.md` → `docs/research-direction/V3_RELATIONSHIP_EPISODE_DESIGN_001.md`
- `V3_RELATIONSHIP_EPISODE_TEST_MATRIX_001.md` → `docs/testing/V3_RELATIONSHIP_EPISODE_TEST_MATRIX_001.md`

The older V1/V2 mixed archive's `VALIDATION_REPORT.txt` required a corrective action: its Git archival snapshot previously contained only a failed-read placeholder, while the original 840-byte Library text was recoverable. The original validation content has now been restored below the existing archival provenance header at `docs/archive/library-snapshots/V1/legacy_project_archive/historical_mixed_V1_V2_material/VALIDATION_REPORT.txt`. Commit: `1cd21acce0820a65c4ef0284aba1384bffc3b876`. It is explicitly labelled historical evidence, not current V2 release validation. GitHub read-back verification is the next check.

The V1 archive also contains large CSV datasets (including multi-megabyte annual/seasonal results), Python source snapshots, images and ZIP bundles. These are not to be imported blindly into ordinary Git. They require file-by-file provenance, duplication, version and storage-policy decisions. The current archive paths are preserved pending that review.

No Library source files were modified or deleted.


## Reconciliation progress — recovered V2 archive manifest (28 December 2026)

The Library's `README_V2_corrected.txt` (5,762 bytes) also had a failed-read placeholder in the existing Git archive. The original text was recovered and restored at the same archival path. As required by the user's earlier terminology decision, the historical project title and one related phrase were normalised in the archived copy; the header records that this is a terminology-normalised recovery, not a byte-identical copy. The model results, experiment scale and limitations were retained. The file is explicitly historical and not a current V2 release specification.

Commit: `c00dcbe4b5d90fbb0a9b732980bd4ac2a753e96f`. GitHub read-back confirms the recovered content, normalized title and removal of the obsolete terminology. The large data/code/image/ZIP assets remain under separate provenance and storage review.


## V1/V2 binary and dataset disposition — preliminary (28 December 2026)

The Library V1 legacy mixed V1/V2 archive contains the following non-Markdown assets, with source sizes from the Library listing:

- CSV/data: `scenario_annual_results.csv` (~6.5 MB), `season_level_results.csv` (~18.5 MB), `annual_results.csv` (~335 KB), plus small scenario summary/comparison tables.
- Python source snapshots: four named V1/V2 scripts (approximately 9–26 KB each), including two reviewed-source filenames with the same reported size (17,982 bytes) that require hash/content comparison before any equivalence claim.
- ZIP bundles: `hunter_gatherer_v2_corrected_bundle.zip` (~3.5 MB) and `hunter_gatherer_simulation_v1.zip` (~7.6 MB).
- PNG outputs: four charts (~37–99 KB).

**Disposition:** retain the Library originals untouched pending a separate asset audit. Do not add ZIP bundles or large raw datasets to ordinary Git. Do not treat plots or generated CSV outputs as authoritative source documentation. Before any asset migration, compare hashes against existing Git releases/archives, establish which source/version generated each output, check whether a reproducible source/configuration is present, and choose an appropriate durable storage mechanism. The V1/V2 code snapshots likewise require provenance and duplicate checks against canonical frozen releases; their presence in this old mixed archive does not authorise replacing active V2 source.

This is a preliminary storage/provenance classification, not a final file-by-file disposition of all assets.
