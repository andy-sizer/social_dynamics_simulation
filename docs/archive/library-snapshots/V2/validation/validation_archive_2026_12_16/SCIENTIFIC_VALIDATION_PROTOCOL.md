# Archived Library snapshot: SCIENTIFIC_VALIDATION_PROTOCOL.md

**Original Library path:** `/social dynamics/V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# Social Dynamics Simulation
## Version 2 Scientific Validation and Parameter Sensitivity Protocol

**Document status:** Project protocol, version 1.0  
**Date:** 16 December 2026  
**Applies to:** Reviewed Version 2 (V2) model and separately developed future versions  
**Purpose:** Define a reproducible programme for testing model behaviour, identifying influential assumptions, and assessing the robustness and empirical plausibility of conclusions.

---

## 1. Purpose and scientific stance

The programme asks: **Which model assumptions and mechanisms drive the simulated outcomes, how large are their effects, and under what conditions do those effects change?** It is both software verification and scientific model evaluation. A successful run is not evidence that a model is a valid account of human society.

V2 is a stylised experimental model, not a reconstruction, forecast, or direct representation of a particular hunter-gatherer population. Results must be described as conditional consequences of the model's rules. The programme must actively seek counterexamples to attractive conclusions.

## 2. Version control and preservation

- Preserve V1 unchanged.
- Preserve the reviewed V2 source as the reference implementation. Experimental code must import it and create independent configurations; it must not silently edit its mechanisms.
- Keep experimental runners, configuration files, outputs, and reports separate from the reference source.
- Record the exact source-file hash, software environment, configuration, and random seeds for every study.
- Develop V3 separately. Changes motivated by validation findings must be documented and tested against the V2 reference.

## 3. Reviewed V2 model: scope and baseline

The reviewed V2 configuration defines 200 people, 40 households, 10 camps, 100 years, four seasons per year, and 30 runs. Its default parameters include:

| Parameter | V2 baseline | Meaning in current implementation |
|---|---:|---|
| resource_abundance | 1.65 | Mean seasonal resource supply scale |
| predictability | 0.75 | Controls environmental shock volatility; higher means more predictable |
| concentration | 0.25 | Controls variation in camp-level resource shocks |
| mobility | 0.50 | Annual probability of reassignment among camps |
| cooperation | 0.75 | Fraction of donor surplus offered in within-camp sharing |
| sanction_strength | 0.50 | Fraction of eligible hoarded surplus subject to redistribution |
| hoarding_threshold | 2.0 | Reserve threshold per adult before eligible excess is counted |
| storage_capacity_per_adult | 5.0 | Maximum custodial store per adult |
| spoilage_rate | 0.12 | Fraction of stored food lost each season |
| skill_variation | 0.12 | Lognormal productivity/skill variation parameter |
| cultural_skill_transmission | 0.35 | Weight given to household mean skill in offspring skill |
| competitive_effort | 0.15 | Productivity-linked effort adjustment |
| annual_mortality | 0.025 | Baseline annual mortality probability before age adjustments |
| annual_birth_probability | 0.035 | Annual birth probability for eligible ages 18–42 |
| subsistence_need | 1.0 | Seasonal need per person aged three or older |
| target_population | 200 | Artificial population regulator target |

The V2 model treats household stores as temporary custodial subsistence reserves. It explicitly excludes private land ownership and wealth inheritance. Its reserve Gini and top-decile reserve share are therefore **proxies for inequality in stored subsistence resources**, not measures of private property, durable wealth, status, or power.

### 3.1 Important model limitations to retain in all reports

1. The population regulator adds or removes people to move population toward `target_population`. Demographic outcomes are consequently constrained by a numerical stabiliser and cannot be interpreted as unconstrained natural population dynamics.
2. Household reserve inequality is calculated over household reserve-per-member values. It is not individual-level wealth inequality.
3. The current model has no explicit private property, inheritance, political institutions, religious groups, occupational associations, or formal leadership system.
4. The current sanction mechanism is a simplified conditional redistribution rule, not a complete model of norm enforcement or political authority.
5. Initial household stores are zero; an initial resource-distribution experiment cannot be claimed without adding a documented initial-condition mechanism in a separate experimental model branch.
6. The reserve-return logic requires a dedicated conservation test for the edge case in which all households become extinct. If no recipient household exists, the present implementation has no persistent commons ledger to receive the food. This must be resolved or explicitly bounded before claiming full resource conservation.
7. The model's seasonal resource supply, camp shocks, skill differences, and storage caps jointly shape the food economy. Parameter interpretations must reflect the implemented equations, not intuitive labels alone.

### 3.2 Baseline status

The reviewed source baseline has now been independently re-executed for 30 runs × 100 years, using seed 20261120 and the seed rule `base_seed + run_index × 7919`. Across all run-years, the reproduced means are: reserve Gini 0.225060; top 10% household reserve share 0.178571; food insecurity 0.00009375 (0.009375%); mean reserve per person 2.313267; sanction events 0; population 200. These reproduce the previously recorded prototype values to rounding. The year-100 means differ from the run-year averages and are reported separately in the baseline manifest. This confirms reproducibility for this configuration, not scientific validity. The top 10% statistic is calculated over households, not individuals. Machine-readable baseline outputs and the manifest accompany this protocol.

## 4. Verification gates before scientific interpretation

The following checks precede substantive interpretation:

- [ ] Exact reviewed V2 file and SHA-256 hash recorded.
- [ ] Required dependencies and Python version recorded.
- [ ] Deterministic repeatability confirmed for identical seed and configuration.
- [ ] Multiple-seed variation quantified.
- [ ] Household membership and reserve accounting checked through births, deaths, and household extinction.
- [ ] Extinct-household reserve return tested, including the all-households-extinct edge case.
- [ ] Stores never become materially negative; transfers and sanctions conserve food except for explicitly modelled spoilage and consumption.
- [ ] Population regulator effects measured and clearly labelled.
- [ ] Metric definitions and denominators verified.
- [ ] Baseline results reproduced before they are used as a comparator.

Any failed gate is recorded as a model issue, not hidden by adjusting results after the fact.

## 5. Outcomes and operational definitions

Collect annual time-series data and run-level summaries. At minimum:

| Domain | Measure | Interpretation / caution |
|---|---|---|
| Demography | Population, household count, mean age | Population is constrained by the regulator |
| Resource inequality | Household reserve Gini | Inequality in reserve-per-member proxy only |
| Resource concentration | Top 10% household share of reserves | Top decile is households, not people |
| Subsistence | Food insecurity rate | Share of eligible people with a seasonal shortfall; verify aggregation |
| Reserves | Mean reserve per person; post-consumption reserve | Verify denominators and seasonal/yearly aggregation |
| Enforcement | Sanction events | Event count, not necessarily sanction severity or legitimacy |
| Cooperation | Transfer volume/rate | Add explicit instrumentation if not currently exported |
| Competition | Harvest allocation and eligible hoarding | Add instrumentation if required; do not infer from sanctions alone |
| Social stability | Household persistence/extinction | Add event-level instrumentation where needed |

For every metric, document its unit, population at risk, aggregation rule, and whether it is a final-year value or a time average. Annual records are not independent replicates; the independent experimental unit is the simulation run.

## 6. First-pass one-factor-at-a-time sensitivity design

Use a baseline and vary one implemented parameter at a time. The following five-point levels are proposed for an initial screening study; they are design choices, not empirically established plausible bounds. Review ranges after inspecting model response and relevant evidence.

| Factor | Tested levels | Notes |
|---|---|---|
| Resource abundance | 0.75, 0.90, 1.00, 1.10, 1.25 × baseline | Multipliers of baseline `resource_abundance` |
| Predictability | 0.25, 0.50, 0.75, 0.90, 1.00 | Higher value reduces seasonal shock volatility |
| Camp concentration | 0, 0.125, 0.25, 0.375, 0.50 | Implemented camp-shock dispersion parameter |
| Mobility | 0, 0.25, 0.50, 0.75, 1.00 | Annual camp reassignment probability |
| Cooperation | 0, 0.25, 0.50, 0.75, 1.00 | Fraction of eligible surplus offered for sharing |
| Sanction strength | 0, 0.25, 0.50, 0.75, 1.00 | Conditional redistribution strength |
| Spoilage | 0, 0.06, 0.12, 0.18, 0.24 | Fraction lost each season |
| Storage capacity | 2.5, 3.75, 5.0, 6.25, 7.5 | Units per adult |
| Annual mortality | 0.010, 0.0175, 0.025, 0.0325, 0.040 | Baseline probability before age adjustment |
| Birth probability | 0.015, 0.025, 0.035, 0.045, 0.055 | Probability for eligible ages |
| Competitive effort | 0, 0.075, 0.15, 0.225, 0.30 | Productivity-linked effort parameter |
| Skill variation | 0, 0.06, 0.12, 0.18, 0.24 | Lognormal skill dispersion parameter |

The runner must retain all baseline and treatment configurations, exact values, seeds, source hash, and annual records. Use common random numbers (the same run seeds across conditions) for paired comparisons, while recognising that changing mechanisms can alter the sequence and interpretation of random draws.

## 7. Repetition and statistical reporting

- Initial screening: at least 30 independent runs per condition.
- Extend to 100 or more runs where variability or uncertainty remains substantial.
- Use the simulation run, not each annual row, as the independent unit for confidence intervals and statistical comparisons.
- Report mean, median, standard deviation, sample size, and 95% confidence intervals for run-level endpoint and time-averaged metrics.
- Report paired differences from baseline using matched run seeds.
- Report effect sizes and uncertainty, not p-values alone.
- For skewed or bounded outcomes, supplement normal-approximation intervals with bootstrap intervals or suitable distribution-aware methods.
- Correct for multiple comparisons or label exploratory comparisons clearly.

## 8. Interaction experiments

One-factor-at-a-time screening does not estimate interactions. After screening, use a pre-registered factorial or fractional-factorial design for at least:

1. Cooperation × resource scarcity.
2. Cooperation × sanctions.
3. Scarcity × initial resource inequality (only after a separate, documented initial-condition mechanism exists).
4. Resource predictability × storage capacity.
5. Mobility × camp-level concentration.
6. Mortality × birth probability (interpreted in light of the population regulator).

For sufficiently stable model outputs and a validated parameter domain, consider variance-based global sensitivity analysis (e.g., Sobol indices). Do not calculate or interpret Sobol indices from an unexamined design or parameters with dependent distributions without addressing those assumptions.

## 9. Structural and initial-condition experiments

Household number, camp number, population size, initial age/skill composition, and initial reserve distribution are structural or initial-condition choices, not all ordinary scalar parameters. Test them in separately labelled designs while holding total population or other relevant quantities constant where appropriate. Avoid changing several structural dimensions simultaneously unless using a designed factorial experiment.

Because V2 starts with zero household stores and does not implement a configurable initial reserve distribution, an equal-versus-unequal initial wealth test is currently **out of scope for unmodified V2**. If required, implement it as a clearly versioned experimental branch; do not silently patch the reviewed reference model.

## 10. Empirical and theoretical assessment

Compare model mechanisms and qualitative patterns with independent anthropological, archaeological, ecological, and historical evidence on sharing, storage, mobility, resource variability, household organisation, sanctions, and egalitarian institutions. Seek contradictory evidence and alternative explanations as deliberately as supporting evidence.

Separate:

- calibration evidence used to choose parameter ranges;
- independent validation evidence used to assess model behaviour;
- illustrative case studies that provide context but do not independently validate the model.

Do not tune the model to one case and then claim that same case as independent validation. Record where evidence is sparse, culturally specific, or not directly comparable to the model's constructs.

## 11. Interpretation categories

Classify conclusions as:

- **Robust:** persists across a defensible range of parameters, seeds, and relevant structural choices.
- **Conditional:** occurs only under identifiable conditions or interactions.
- **Fragile:** disappears or reverses under modest plausible changes.
- **Emergent:** arises from interactions among rules rather than being directly imposed as an outcome.
- **Unresolved:** evidence, measurement, or implementation is insufficient.

A parameter's large effect does not prove that its value is realistic. A small effect does not automatically make a mechanism unimportant; it may be redundant, weakly implemented, or masked by another mechanism.

## 12. Required research outputs

1. Versioned protocol and change log.
2. Parameter register with definitions, units, baseline values, ranges, and rationale.
3. Reproducible runner and environment/dependency record.
4. Machine-readable manifest including model hash, configuration, seed rule, and execution date.
5. Annual run-level data and independent run-level summaries (CSV).
6. Condition-level summary with confidence intervals and paired baseline differences (CSV).
7. Plots of time trajectories and parameter-response relationships.
8. Statistical report describing uncertainty, effect sizes, limitations, and multiple-comparison handling.
9. Empirical evidence review with supporting and contradictory findings.
10. Reproducibility archive and a V3 design-decision log.

## 13. Acceptance criteria

V2 sensitivity work is complete only when:

- [ ] Verification gates are passed or outstanding failures are explicitly bounded.
- [ ] Baseline is reproduced from the reviewed source.
- [ ] Implemented parameter families are screened over documented ranges.
- [ ] Major interactions are tested with a designed experiment.
- [ ] Random variation and uncertainty are quantified at run level.
- [ ] Sensitivity rankings and effect sizes are reported without overstating causality.
- [ ] Structural and initial-condition limitations are addressed.
- [ ] Empirical comparisons include contradictory evidence and independent validation material.
- [ ] Robust, conditional, fragile, emergent, and unresolved conclusions are distinguished.
- [ ] Outputs can be regenerated from the archived source, configuration, dependencies, and seeds.

## 14. V3 implications

Use V2 findings to prioritise V3 mechanisms rather than adding complexity for its own sake. Candidate areas include richer voluntary and organised associations (kinship, religious, occupational/trade, political, and other groups), group formation and persistence, cooperation and resource pooling, influence and competition, leadership, property and inheritance (only as explicit new mechanisms), and ecological variation. Each new mechanism should have a stated theoretical rationale, measurable outcomes, and a plan for empirical assessment.

Retain the separate V3 performance framework: reproducible workloads, runtime, memory use, scaling, profiling, and regression comparisons. Keep the architecture Rust-ready, but profile before porting performance-critical components; validate cross-language equivalence if Rust is introduced.

---

**Protocol principle:** The model must be exposed to attempts at falsification. A result that survives well-designed changes in assumptions, stochastic variation, and independent empirical comparison is more informative than a result that merely appears repeatedly under one preferred configuration.