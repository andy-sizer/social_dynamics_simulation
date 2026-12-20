# Archived Library snapshot: V2_FOLLOW_ON_STATUS_2026-12-18.md

**Original Library path:** `/social dynamics/V2/V2_FOLLOW_ON_STATUS_2026-12-18.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2 follow-on status — 2026-12-18 (updated after V2.0.4)

## Release state

- V1 and earlier V2 releases remain preserved.
- V2.0.3 remains the reliability baseline and is unchanged.
- V2.0.4 has completed its agreed five-step statistical and sensitivity programme and has a separately packaged source release and experiment evidence archive.

## V2.0.4 completed work

1. Statistical corrections: common-random-number seed blocks treated as paired replicates; paired high-minus-low contrasts and Student-t uncertainty across independent blocks; explicit distinction between exploratory OA interactions and targeted follow-up.
2. Preliminary study: 135/135 simulations (27 rows × 5 replicates), 10 years, population 80, zero failures.
3. Full sensitivity study: 810/810 simulations (27 rows × 30 replicates), 100 years, population 200, zero failures.
4. Targeted interaction study: 2,430/2,430 simulations (3 pairs × 3 backgrounds × 9 cells × 30 seed blocks), 100 years, population 200, zero failures.
5. Evaluation and documentation: 23 tests passed; model-matrix alias diagnostics and full analysis/test reports produced.

The targeted pairs were resource abundance × storage capacity; annual mortality × storage capacity; and concentration × cooperation. Each was tested under central, scarcity/unpredictability, and abundance/predictability backgrounds.

## Statistical qualifications retained

The 27-row OA does not identify all 66 pairwise interactions. The main-effects model has rank 25; the model containing all pairwise interactions has 289 columns but rank 27. OA interaction summaries remain exploratory. Targeted interaction tests use four orthogonal contrasts, with Holm adjustment within each pair/background family of 48 outcome/contrast tests. Cross-background comparisons are descriptive and not globally multiplicity-adjusted.

## Not included

No explicit famine, drought, earthquake, epidemic, warfare or other disaster event mechanisms were introduced in V2.0.4. These remain separate future work and are not simulated by the current sensitivity runner.

## Persistent release location

V2.0.4 source, analysis, test report and experiment evidence are published under `/social dynamics/V2/V2.0.4/`. See `V2_0_4_RELEASE_STATUS_2026-12-18.md` for file hashes and verification details.