# Archived Library snapshot: V2_0_4_RELEASE_STATUS_2026-12-18.md

**Original Library path:** `/social dynamics/V2/V2.0.4/V2_0_4_RELEASE_STATUS_2026-12-18.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.4 release status — 2026-12-18

**Status:** five-step statistical/sensitivity programme complete; release package and evidence archive prepared and locally verified.  
**Baseline:** V2.0.3.  
**Scope:** paired seed-block inference, screening-design alias qualifications, full multifactorial sensitivity run, and targeted 3x3 interaction experiments. No disaster mechanisms added.

## Completion evidence

| Stage | Completed / expected | Failures | Status |
|---|---:|---:|---|
| Statistical methodology and tests | 23 tests passed | 0 | Complete |
| Preliminary screening check | 135 / 135 | 0 | Complete |
| Full OA screening | 810 / 810 | 0 | Complete |
| Targeted interaction experiments | 2,430 / 2,430 | 0 | Complete |
| Integrated analysis and release documentation | 4 core documents | 0 | Complete |

The preliminary study used 5 replicates per row, 10 years and initial population 80. The full OA and targeted interaction studies used 30 common seed blocks, 100 years and initial population 200. All manifests report `complete`; checkpoint totals match expected simulation totals; failure records are empty.

## Statistical decisions

- Common random-number seeds are paired replicate blocks. Main-effect high-minus-low uncertainty is calculated across independent seed blocks.
- OA pairwise interaction tables remain exploratory. A 25-column main-effects model has rank 25; a 289-column model containing all two-factor interactions has rank 27 on the 27-row OA, confirming extensive aliasing.
- Targeted interaction pairs: resource abundance × storage capacity; annual mortality × storage capacity; concentration × cooperation.
- Each pair was tested in central, scarcity/unpredictability and abundance/predictability backgrounds, with 30 seed blocks per cell.
- Four orthogonal linear/quadratic interaction contrasts were calculated per 3x3 table. Holm adjustment is applied within each pair/background family of 48 tests (12 outcomes × 4 contrasts).

## Files

- `Social_Dynamics_V2_0_4_source_package.zip`
- `V2_0_4_experiment_evidence.zip`
- `README_V2_0_4.md`
- `V2_0_4_ANALYSIS_REPORT.md`
- `TEST_REPORT_V2_0_4.md`

SHA-256:

- Source package: `5467f4e9d1e4a5e0bb0346e4e5a8c222e2ab4ee1bfd3d092ebf438f082b18e23`
- Experiment evidence: `dc01d9e3518410232bf299d9472f2b8b7dfb8499de2b2fe163d08551ed7c017c`

Both ZIP archives passed integrity testing. The source package passed Python compilation and the 23-test suite. The evidence archive contains the three experiment manifests, checkpoints, and analysis outputs.

## Release safeguards

V2.0.3 and earlier versions remain unchanged. V2.0.4 is a separate version. No disaster mechanisms were added; those remain separate future model work.