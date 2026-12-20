# V2.0.4 Experiment Protocol
**Status:** Reconstructed from the analysis report and experiment descriptions.

## A. Multifactorial screening
- Design: 27-row, 12-factor, three-level orthogonal-array screening design.
- Replication: 30 replicate runs per design row in the full experiment.
- Duration: 100 simulated years.
- Initial population: 200.
- Base seed: 20261120.
- Seed-block rule: `base_seed + run_index * 7919`, with the same run index used across design rows.
- Total: 27 × 30 = 810 simulations.

The preliminary machinery check used 5 replicates per row, 10 years and initial population 80: 27 × 5 = 135 simulations.

## B. Targeted interaction experiments
Three pairs:
1. Resource abundance multiplier × storage capacity per adult.
2. Annual mortality × storage capacity per adult.
3. Concentration × cooperation.

Three backgrounds:
- Central: non-pair factors at model baseline.
- Scarcity/unpredictability: non-pair factors at low screening levels.
- Abundance/predictability: non-pair factors at high screening levels.

Each pair/background uses a 3×3 grid, 30 matched seed blocks, 100 years and initial population 200. Total: 3 × 3 × 9 × 30 = 2,430 simulations.

## C. Interpretation
The OA is a screening design. The targeted 3×3 studies support inference only for the selected pairs and specified backgrounds. The design does not cover every possible interaction or establish empirical validity outside the model and tested ranges.

---

## Git archive note — V2.0.7 migration (20 December 2026)

This is a historical V2.0.4 project-control record migrated from the ChatGPT Library. Its statements about publication in the Library, pending repository actions, and version status are historical as of the dates stated in the body; they are not current project status. The Git repository is now the canonical home for project records. Preserve this record for provenance; do not treat it as authorisation to modify the frozen V2.0.4 baseline.
