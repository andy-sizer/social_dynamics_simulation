# Archived Library snapshot: V2_0_3_RELEASE_STATUS_2026-12-18.md

**Original Library path:** `/social dynamics/V2/V2.0.3/V2_0_3_RELEASE_STATUS_2026-12-18.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.3 release status

**Date:** 18 December 2026  
**Status:** VERIFIED AND PUBLISHED  
**Canonical Library location:** `/social dynamics/V2/V2.0.3/`

## Release artefacts

- `Social_Dynamics_V2_0_3_source_package.zip` — complete seven-file source package.
- `README_V2_0_3.md` — scope, usage, checkpoint/resume instructions, disaster scope and V2.0.4 statistical work.
- `TEST_REPORT_V2_0_3.md` — independent test and end-to-end verification record.
- `V2_0_3_54_run_verification_evidence.zip` — 54-run manifest, 54 per-replicate checkpoints, annual and summary CSVs, failure log, resume log and report.

## Verification gates

- Clean extraction of the final source ZIP: **19 tests passed**.
- Full default multifactorial end-to-end run: **54/54 simulations complete** (27 design rows x 2 replicates; all 12 factors).
- Annual rows: 108; run summaries: 54; main-effect summaries: 36; pairwise interaction cells: 594; plots: 72.
- Pairwise design-balance validation passed.
- Overflow accounting identity maximum absolute discrepancy: `1.5987211554602254e-14`.
- Resume of the complete study: all 54 checkpoints validated and aggregate outputs rebuilt.
- Injected run failure: recorded, study marked incomplete, remaining runs continued, missing run recovered by resume.
- Checkpoint payload tampering and changed experiment settings: rejected.

## Source and package hashes

- Model SHA-256: `afd5e11bcd9c648785e0c75ca3fa4d9ab9657c86aa92befef1b1fb30de33e9af`
- Runner SHA-256: `c616d8c70adf4d505bf7029163acd6dffc36ef36cf2bd8909ed1dc3834385c50`
- Source package SHA-256: `777fd63d748b1822e72a32efa9283f496169dee2670b1178737a4bb7068857bf`
- Verification evidence ZIP SHA-256: `f08901dbd1584758f7f2089a0ae4f7da4b8c0d9819d1187541001ab3e01823e3`

## Scope decisions retained

V2.0.3 is a reliability release, not a change to the scientific mechanisms. The old “Social Dynamics Simulation” framing has been removed from the model title and current-facing project documentation. The explicit prohibition on private land ownership and wealth inheritance remains unchanged.

No famine, earthquake, drought or other event-driven disaster mechanism is added in V2.0.3. The agreed controlled-shock sequence remains later work, after core accounting and runner reliability: temporary resource reduction for famine, geographically differentiated production loss for drought, and localised productive-asset/storage damage with displacement and recovery for earthquake-like events. These are experimental mechanisms, not assumed causes of inequality.

V2.0.4 remains responsible for the statistical qualifications: paired/common-random-number analysis across seed blocks, uncertainty across independent blocks, explicit treatment of interaction aliasing, and targeted confirmatory 3x3 interaction experiments across multiple backgrounds.

## Provenance and preservation

The source baseline was the V2.0.2 ZIP uploaded by the user on 18 December 2026. The package was rebuilt from its extracted source files. V1, V2.0.1, V2.0.2 and the historical recovery-control note were not modified or deleted. The prior root-level ZIP with the same V2.0.3 basename was left untouched; this versioned-folder release is the canonical verified package.