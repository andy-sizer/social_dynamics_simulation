# V2.0.6 Long-Horizon Scientific Review

**Review date:** 20 December 2026  
**Study reviewed:** PR #15 — replicated 1,000-year reserve and demographic experiments  
**Study merge:** `36b4e86ce9fe2c07dc403117adc1e83955fbe7c0`  
**Review branch synchronisation:** PR #17, merge `8cf065887e95ff37657fdeb0fa61b494ee9afe79`  
**Status:** Scientific review completed. Findings are model-internal and exploratory. No production mechanism change is approved.

## 1. Executive determination

The study is technically reproducible and its accounting checks are strong. Its principal conclusions are supported as descriptions of the current model:

1. The fixed-target population regulator, rather than natural demographic balance, maintains population stability.
2. Household counts continue to fall over the 1,000-year horizon.
3. Household- and person-weighted per-capita reserve Gini measures decline over the later part of the run, while household-total reserve concentration behaves differently.
4. The household top-decile measure is too coarse and denominator-sensitive to carry strong conclusions at the observed household counts.
5. Default resource abundance leaves food insecurity almost absent.

The source-code review reveals a more fundamental qualification: the present model has no ordinary household-formation or household-splitting process. Births remain in a parent's existing household, and regulator additions are placed in randomly selected existing households. Household count therefore has no normal positive flow. The observed consolidation is not simply an emergent demographic discovery; it is strongly constrained by the model's household-lifecycle rules.

The regulator is also not a neutral population correction. It adds age-zero individuals to existing households and removes randomly selected individuals. Its operation changes age structure, household composition and future demographic events. The regulator-target treatments consequently compare different demographic interventions, not merely different population sizes.

**Overall verdict:** accept the study as a successful diagnostic and measurement experiment; qualify its demographic and household-structure interpretations; do not change production mechanisms on this evidence alone.

## 2. Study integrity and reproducibility

- 30 seed blocks for each of three regulator targets (150, 200, 250).
- Initial population 200, 40 households and 10 camps in every treatment.
- 1,000 years per run: 90 runs and 90,000 annual observations.
- Both independent GitHub Actions study runs succeeded and produced identical decompressed trajectories and derived summaries.
- All annual population and household accounting identities passed; all treatment/seed/year rows were present and unique.
- The annual economic and reserve measurements are pre-demographic-transition; demographic flow fields describe the following transition.
- No demographic probabilities, regulator rules, transition order, model source or RNG calls were changed by the experiment.

The archived data were independently inspected for this review. The archive contains 90,000 annual rows and the expected 30 seed blocks per treatment. The full output bundle is also retained in the Project Library. GitHub Actions artifacts are scheduled to expire on 20 March 2027.

## 3. Findings confirmed by review

### 3.1 Population stability is regulator-imposed

At target 200, the mean cumulative flows per seed block over 1,000 years were approximately 2,441 natural births, 6,119 natural deaths, 3,810 regulator additions and 132 regulator removals. The natural net loss (about 3,678) is almost exactly offset by the regulator's net gain (about 3,678).

This is a mechanical consequence of the fixed-target rule, but the diagnostics quantify its magnitude. It is not evidence of natural demographic equilibrium.

### 3.2 The treatments contain an initial population shock

All treatments begin with 200 people. During the first demographic transition, mean natural births and deaths were 7 and 6. The regulator then:
- target 150: removed 51 people;
- target 200: removed 1 person;
- target 250: added 49 people.

The target-150 and target-250 treatments therefore include a substantial first-year intervention that the target-200 treatment does not. This is legitimate for the experiment as executed, but the results mix a one-off adjustment from the common initial population with the subsequent long-run effect of the target. A follow-up intended to compare steady target regimes should start each treatment at its own target population, or explicitly include initial population as a separate experimental factor.

### 3.3 The regulator changes the composition of the population

Code inspection confirms that regulator additions are age-zero individuals placed in a randomly selected existing household. Regulator removals select random individuals. This is not an age-neutral correction: it injects young people, changes household sizes and affects future age-specific births and deaths.

The regulator's demographic contribution should therefore be analysed as a distinct intervention with at least three components: number of people added/removed, age composition of those people, and household placement. The current study quantifies the first component but does not report enough age- and household-level detail to separate the others.

### 3.4 Household consolidation is partly a structural consequence of the model

Natural births are assigned to the parent's existing household. There is no ordinary process for household formation, fission or splitting. Regulator additions also join existing households; a new household is created only if no household survives to receive an addition.

Consequently, household count is normally non-increasing. Natural household extinctions are correctly recorded as the main observed source of household loss, but the model contains no balancing household-formation process. The decline from 40 households to means of 17.43, 23.43 and 28.03 is therefore conditional on a one-way household-lifecycle structure. It should not be interpreted as evidence that real-world households naturally consolidate in this way.

The report's finding that household count is still declining in years 501–1,000 is correct. However, extending the horizon without first examining this structural constraint risks measuring the continued operation of a one-way rule rather than discovering a meaningful equilibrium.

### 3.5 Inequality conclusions depend on the estimand

Household per-capita reserve Gini and person-weighted per-capita reserve Gini decline between early and late windows. Household-total reserve Gini remains around 0.306–0.307 in the late window and does not show the same target contrast.

These measures answer different questions:
- household per-capita Gini gives each household one observation;
- person-weighted per-capita Gini repeats the household's per-capita reserve for each member;
- household-total Gini compares total custodial reserves across households.

None measures comprehensive wealth or individually owned property. The person-weighted measure is not individual ownership: it assigns each member the same household per-capita custodial reserve.

The modest target-250 versus target-200 difference in per-capita Gini (about -0.0041) is statistically distinguishable from zero in the exploratory intervals, but it is small and remains conditional on the regulator and household-lifecycle assumptions.

### 3.6 The household top-decile statistic is unsuitable as a primary outcome

The implementation selects `ceil(0.1 × number_of_households)` whole households. With 17 households it selects 2 (11.8%); with 21 households it selects 3 (14.3%). Small changes in household count can therefore change the number of observations included in the top group discontinuously.

This is a concrete reason why household top-decile share can diverge from person-weighted top share as household counts change. The strong negative correlation between household count and household top share at target 200 (r about -0.967) is a warning about denominator and group-size sensitivity; it is not evidence of a causal inequality mechanism.

Use Gini and person-weighted measures as primary descriptive outcomes. Retain household top-share measures only with explicit group counts and a sensitivity analysis using fractional-decile and fixed top-k definitions.

### 3.7 Food insecurity is at a floor, but storage overflow is substantial

In years 501–1,000, mean food insecurity was approximately:
- target 150: 0.000226;
- target 200: 0.000041;
- target 250: 0.000012.

Over the same period, mean standing overflow stock was approximately 605, 801 and 1,000 units respectively. Overflow is tracked as inaccessible, perishable stock, not household-available food. The model can therefore have near-zero food insecurity while accumulating substantial overflow: current abundance is sufficient for subsistence, while storage capacity constrains how much surplus can be retained.

This is a useful new diagnostic. It supports a joint resource-abundance × storage-capacity experiment rather than interpreting the food-insecurity floor as evidence that storage is irrelevant.

## 4. Statistical review

The 30 seed blocks per treatment provide a substantial improvement over the earlier three-seed benchmark. Confidence intervals across seed blocks are appropriate descriptive uncertainty summaries for each treatment.

The same seed values were assigned across treatments, but divergent population and household trajectories consume random numbers differently. These are matched starting-seed blocks, not guaranteed common-random-number trajectories. The review recalculated selected target-250 versus target-200 late-period contrasts using both paired-by-seed and unpaired Welch intervals. They were very similar:
- household per-capita Gini difference: -0.00409; paired 95% CI [-0.00736, -0.00083], Welch CI [-0.00747, -0.00072];
- person-weighted Gini difference: -0.00412; paired 95% CI [-0.00729, -0.00095], Welch CI [-0.00719, -0.00105].

The observed cross-treatment correlations of seed-block outcomes were weak for these measures (about 0.10 for household Gini and -0.02 for person-weighted Gini). The paired analysis does not materially change these two conclusions, but future reports should call this a seed-blocked comparison and include unpaired sensitivity intervals where stream coupling is not maintained.

Intervals in the original report are unadjusted for multiple comparisons. Treat them as exploratory, not confirmatory evidence. The study also varies only regulator targets; it does not identify causal effects of resource, storage, cooperation, sanctions or other model mechanisms.

## 5. Review decisions

| ID | Decision | Status |
|---|---|---|
| REV-01 | Accept that the fixed-target regulator imposes population stability in the current model. | Accepted |
| REV-02 | Qualify household consolidation: no ordinary household formation or splitting exists in the current model. | Accepted |
| REV-03 | Treat the regulator as a demographic intervention that changes age and household composition, not as a neutral correction. | Accepted |
| REV-04 | Retain household- and person-weighted reserve Gini as distinct outcomes; do not collapse them into one inequality measure. | Accepted |
| REV-05 | Do not use whole-household top-decile share as a primary inequality outcome without fractional and fixed-k sensitivity checks. | Accepted |
| REV-06 | Prioritise resource abundance × storage capacity because food insecurity is at a floor while overflow remains substantial. | Accepted |
| REV-07 | Do not claim equilibrium at year 1,000; defer a longer-horizon equilibrium claim until household lifecycle and regulator effects are better understood. | Accepted |
| REV-08 | Make no production demographic or resource-allocation mechanism change from this study alone. | Accepted |

## 6. Recommended next experimental programme

### Priority 1 — Household and demographic structure diagnostics (measurement-only)

Add annual outputs for:
- household-size distribution (including singleton, small, median and large households);
- population age bins, not only mean age;
- household age/size immediately before natural extinction;
- births and deaths by age and household size;
- regulator additions by age and destination household size;
- regulator removals by age and household size;
- explicit counts of household formation and splitting (currently absent).

This should be an instrumentation-only task. It must preserve the V2.0.4 baseline and must not silently add household formation rules.

### Priority 2 — Regulator and initial-condition experiment

Run a pre-specified comparison that separates natural demography from regulation:
1. current fixed-target regulator, with each treatment initialised at its own target population;
2. no-regulator natural demography, with extinction treated as an absorbing outcome rather than silently restarting or replenishing the population;
3. report extinction time, population trajectory, person-years, births/deaths, household extinction and reserve outcomes while the population exists.

For the no-regulator arm, inequality after extinction is undefined and should be reported as missing/not applicable, not zero. Do not average extinct runs into a misleading zero-inequality result.

A separate follow-up should test the regulator's age and household-placement policies (age-zero additions versus an explicitly specified alternative; additions to existing households versus household formation). Keep these policy alternatives separate from the regulator-off comparison so their effects can be identified.

### Priority 3 — Inequality tail-measure sensitivity

Recalculate household top shares using:
- fractional membership at the 10% boundary, so exactly 10% of the household distribution contributes;
- fixed top-1, top-2 and top-3 household shares;
- the existing whole-household top-decile measure, retained for backward comparison.

Report person-weighted top-10% share and household-total top shares separately. Include household count in every relevant table. Do not change the existing Gini definitions.

### Priority 4 — Confirmatory scarcity and storage experiment

Use a pre-specified 3×3 resource-abundance × storage-capacity design, with levels grounded in the previous V2.0.4 experiments. Use at least 30 independent seed blocks per cell, preserve the current demographic rules for this experiment, and report:
- food insecurity and unmet subsistence need;
- household and person-weighted reserve Gini;
- household-total reserve concentration;
- overflow generated, standing overflow and overflow spoiled;
- reserve levels and population/household diagnostics.

The interaction is the object of interest. Do not use one-factor-at-a-time testing as a substitute.

### Priority 5 — Longer-horizon convergence work

Only after priorities 1–3 clarify the structural demographic assumptions, extend selected experiments to 3,000 years or longer. Pre-specify rolling-window slopes, distributional stability diagnostics and stopping criteria. Report extinction and household-formation constraints. Do not equate a flat endpoint with equilibrium.

## 7. Scope and release safeguards

- V2.0.4 remains frozen and immutable.
- V2.0.5 remains engineering-only and released.
- V2.0.6 remains a scientific measurement and experimentation release.
- The recommended experiments are research tasks, not approval to change production mechanisms.
- Any alternative demographic or household-lifecycle rule must be an explicitly named experimental treatment with separate tests and documentation.
- V3 remains separate; broader institutions and social mechanisms are not pulled into V2.0.6 by this review.

## 8. Reproducibility references

- Study PR #15: https://github.com/andy-sizer/social_dynamics_simulation/pull/15
- Study report: `docs/scientific-model/V2_0_6_LONG_HORIZON_STUDY_REPORT.md`
- Study data archive: Project Library `V2_0_6_LONG_HORIZON_STUDY_DATA.zip`
- Annual data SHA-256: `7f6bd1d9f429216840d61463a11d21d127c568dcaf5f258e7e33a75637933e9d`
- Study runner SHA-256: `82721c62412c6053100a86570fbd3da52f010a4ffd07c3b271263cd03b2026b1`
