# V2.0.4 decision register

## V2.0.4-STAT-001 — Approved five-step statistical and sensitivity programme

- **Date:** 2026-12-18
- **Status:** Approved; implemented and completed
- **Decision:** Follow the five-step V2.0.4 sequence without diversion: (1) correct paired common-random-number inference and document OA interaction aliasing; (2) run a five-replicate preliminary verification study; (3) run the full 30-replicate OA sensitivity study; (4) run targeted 3x3 interaction experiments across multiple backgrounds; (5) evaluate and document results.
- **Rationale:** The runner must be statistically qualified and tested before its full study is treated as evidence. The OA is a screening design and cannot identify all 66 pairwise interactions in the 12-factor study. Targeted factorial follow-ups are therefore required.
- **Source conversation:** Social Dynamics Simulation V2.0.4 work, 2026-12-18; user explicitly accepted the recommended sequence and instructed that it not be diverted.
- **Affected artefacts:** `sensitivity_runner_v2_0_4.py`, `targeted_interactions_v2_0_4.py`, `test_v2_0_4_statistics.py`, `test_v2_0_4_targeted_interactions.py`, `README_V2_0_4.md`, `V2_0_4_ANALYSIS_REPORT.md`, `TEST_REPORT_V2_0_4.md`, `V2_0_4_RELEASE_STATUS_2026-12-18.md`.
- **Outcome:** 23 tests passed; preliminary 135/135; full screening 810/810; targeted interaction experiments 2,430/2,430; no simulation failures. See analysis and test reports for qualifications and interpretation.

## V2.0.4-STAT-002 — Treat common random-number seeds as paired replicate blocks

- **Date:** 2026-12-18
- **Status:** Implemented and tested
- **Decision:** Calculate high-minus-low factor contrasts within shared seed blocks and estimate uncertainty across independent seed blocks, not across OA-row observations treated as independent.
- **Rationale:** The same seed is deliberately reused across OA design rows; preserving this pairing is required for valid uncertainty estimation under common random numbers.
- **Source conversation:** V2.0.4 statistical qualifications discussion, 2026-12-18.
- **Affected artefacts:** `sensitivity_runner_v2_0_4.py`, `paired_block_contrasts.csv`, analysis and test reports.

## V2.0.4-STAT-003 — Keep OA interaction results exploratory; use targeted 3x3 follow-ups

- **Date:** 2026-12-18
- **Status:** Implemented and tested
- **Decision:** Do not interpret OA pairwise surfaces as independently identified interactions. Use three pre-specified 3x3 pairs across central, scarcity/unpredictability, and abundance/predictability backgrounds, with common seed blocks and within-family Holm adjustment.
- **Rationale:** The 27-row OA model matrix has rank 27, while a model containing the intercept, all 12 main effects and all 66 two-factor interactions has 289 columns. Full interaction identification is impossible in that design.
- **Source conversation:** V2.0.4 statistical qualifications and sequence approval, 2026-12-18.
- **Affected artefacts:** `targeted_interactions_v2_0_4.py`, targeted results, analysis and test reports.

---

## Git archive note — V2.0.7 migration (20 December 2026)

This is a historical V2.0.4 project-control record migrated from the ChatGPT Library. Its statements about publication in the Library, pending repository actions, and version status are historical as of the dates stated in the body; they are not current project status. The Git repository is now the canonical home for project records. Preserve this record for provenance; do not treat it as authorisation to modify the frozen V2.0.4 baseline.
