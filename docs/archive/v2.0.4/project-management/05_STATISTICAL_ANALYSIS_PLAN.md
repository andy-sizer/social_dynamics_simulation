# V2.0.4 Statistical Analysis Plan and Methods Record
**Status:** Retrospective methods record; matches the published analysis report.

## Independent unit and pairing
The independent replication unit for inferential uncertainty is the simulation seed block, not annual observations. The same replicate index across OA rows uses a common random-number seed and is therefore paired.

For each factor/outcome, average across OA rows at each factor level within each seed block; calculate high-minus-low differences within block; then estimate the mean and standard error across the 30 blocks. Report a two-sided 95% Student-t interval with 29 degrees of freedom.

## Screening-design estimability
Using two orthogonal contrasts per three-level factor:
- Intercept + 12 main effects: 25 columns, rank 25 on the 27-row design.
- Intercept + 12 main effects + 66 two-factor interactions: 289 columns, rank 27.
Therefore the design cannot independently identify all 66 pairwise interactions. Pairwise marginal tables and additive-departure summaries are exploratory only.

## Targeted 3×3 interaction analysis
For each 3×3 experiment, decompose the table using linear `[-1,0,1]` and quadratic `[1,-2,1]` contrasts. The four tensor-product coefficients are linear×linear, linear×quadratic, quadratic×linear and quadratic×quadratic. Calculate each within seed block and summarize across 30 blocks.

The report describes unadjusted 95% Student-t intervals and two-sided t-test p-values. Holm adjustment is applied across 48 tests (four interaction contrasts × 12 outcomes) within each pair/background family. Contexts are not globally multiplicity-adjusted; cross-context comparisons are descriptive.

## Qualifications
Thirty blocks are the selected initial replication level, not a universal power guarantee. Statistical significance alone does not establish substantive importance. Results are conditional on model structure, factor levels and background settings. External empirical validity is not established.

---

## Git archive note — V2.0.7 migration (20 December 2026)

This is a historical V2.0.4 project-control record migrated from the ChatGPT Library. Its statements about publication in the Library, pending repository actions, and version status are historical as of the dates stated in the body; they are not current project status. The Git repository is now the canonical home for project records. Preserve this record for provenance; do not treat it as authorisation to modify the frozen V2.0.4 baseline.
