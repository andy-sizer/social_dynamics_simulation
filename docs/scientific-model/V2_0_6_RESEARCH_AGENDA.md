# V2.0.6 Scientific Research Agenda

**Release type:** Scientific-modeling release  
**Starting point:** V2.0.5 engineering branch, preserving the V2.0.4 scientific model  
**Working branch:** `work/v2.0.6-scientific-review`  
**Status:** Scientific review completed; release candidate PR #18 is open against `main`. Reserve measurement (PR #11), demographic transition diagnostics (PR #12), and the long-horizon study (PR #15) are merged into `work/v2.0.6`. No demographic or resource-allocation mechanism changes have been approved.

## 1. Purpose and boundaries

V2.0.6 is the next scientific-modelling release. V2.0.5 remains engineering-only. V2.0.4 remains the frozen scientific reference implementation. The purpose of this agenda is to turn the V2.0.4 statistical findings and the newly inspected V2.0.5 benchmark evidence into a disciplined next research programme.

Do not treat a statistically significant result as empirical truth. All current findings describe the behaviour of this stylised model under its specified mechanisms, parameter ranges and experiment designs.

V2.0.6 should remain a controlled extension of V2.0.4 rather than becoming the broader V3 programme. Geography, complex interest groups, trade/money, writing and other knowledge media, domestication, wheels, and institutional emergence remain V3-scale topics unless explicitly re-scoped.

## 2. New findings from the V2.0.5 evidence review

### 2.1 Apparent long-run levelling of reserve inequality

The benchmark's final household-reserve Gini values were:

| Horizon | Seed 20261120 | Seed 20269039 | Seed 20276958 | Mean |
|---:|---:|---:|---:|---:|
| 10 years | 0.1595 | 0.1252 | 0.1436 | 0.1428 |
| 100 years | 0.2362 | 0.2636 | 0.2067 | 0.2355 |
| 1,000 years | 0.2522 | 0.2433 | 0.2254 | 0.2403 |

The descriptive pattern is a marked rise between 10 and 100 years, followed by a much smaller increase between 100 and 1,000 years. Three seeds and final-year observations are not enough to establish convergence, equilibrium or a stable attractor.

**Research question:** Does inequality converge, drift, cycle or remain path-dependent over long horizons? Which parameters and mechanisms determine that behaviour?

### 2.2 Household consolidation under a fixed target population

The benchmark starts with 200 people and 40 households. Its final annual rows report:

| Horizon | Population | Household count |
|---:|---:|---:|
| 10 years | 200 | 40, 40, 40 |
| 100 years | 200 | 35, 37, 32 |
| 1,000 years | 200 | 23, 23, 22 |

The model's demographic update applies births and deaths, then restores the target population: it creates individuals in randomly selected surviving households when below target and randomly removes individuals when above target. This is an explicit experimental regulator, not a natural demographic process. Household extinction and the regulator can therefore change household size and the unit structure over time.

**Research question:** How much of the observed reserve-inequality pattern is associated with household consolidation and the target-population regulator, rather than only resource allocation, storage, cooperation or sanctions?

### 2.3 The inequality measures are household-level and unweighted

The current model calculates each household's reserve per member, then calculates the Gini across the list of households. Each household therefore contributes one observation regardless of its size. The top-10% reserve-share measure likewise selects the top tenth of households, not the top tenth of people.

This is a valid household-level measure, but it is not an individual-weighted inequality measure. Its interpretation becomes especially important when the number and sizes of households change.

**Research question:** Do conclusions remain similar when reporting (a) household-weighted inequality, (b) person-weighted inequality by assigning each member their household's per-capita reserve, and (c) total household reserve concentration? Report these separately; do not silently substitute one for another.

The current reserve measure is also a temporary food-reserve proxy, not comprehensive wealth or private property.

### 2.4 Resource and storage interactions remain central

The V2.0.4 programme found:
- A substantial mortality × storage-capacity interaction on household reserve Gini in all three tested backgrounds.
- A strong resource-abundance × storage-capacity interaction for mean reserve per person.
- More context-dependent concentration × cooperation interaction patterns.

These were confirmatory targeted experiments for three selected pairs, not a complete search of all possible interactions.

**Research question:** Do these interactions persist under longer horizons, additional seeds, alternative inequality measures and explicit demographic-regulator comparisons?

## 3. Proposed V2.0.6 work programme

### Phase A — Reconstruct trajectories and measurement

1. Reproduce the V2.0.5 benchmark workloads from the frozen source and preserve the exact seed schedule.
2. Retain annual trajectories for every seed, rather than only final benchmark summaries.
3. Add diagnostic outputs for household count, household-size distribution, person-weighted and household-weighted reserve inequality, top shares, mean reserves, food insecurity, sanctions, overflow and demographic flows. PR #11 merged this measurement work: person-weighted per-capita Gini/top share, household-total reserve Gini/top share, and population-weighted mean reserve per person are now reported while legacy household metrics remain unchanged.
4. Record regulator-created and regulator-removed individuals separately from births and deaths. PR #12 adds these transition diagnostics, along with household extinctions and population before/after the natural and regulated stages; it is awaiting CI-backed review.
5. Verify the timing convention: annual outcome rows are recorded before that year's demographic update. Document this when comparing horizon endpoints.
6. Establish longer-horizon checks (for example 100, 300, 1,000 and 3,000 years) and sufficient independent seed blocks to distinguish convergence from drift or stochastic fluctuation.

**Deliverable:** trajectory dataset, diagnostic definitions, reproducibility manifest and descriptive report. No mechanism change is required to begin where existing outputs suffice.

### Phase B — Test the population-regulator and household-structure effect

Design controlled comparisons that isolate:
- the current fixed-target regulator;
- a no-regulator or naturally varying population condition;
- alternative regulator placement rules, if scientifically justified (random allocation to surviving households versus explicit household formation).

These are different demographic assumptions, not implementation optimisations. Define each rule before running it. Avoid changing several demographic rules at once.

Measure births, deaths, regulator additions/removals, household extinction/formation, household size, reserves, food insecurity and all inequality measures. Use common random-number seed blocks where pairing is valid, while documenting that changed event sequences may alter downstream random-number consumption.

**Deliverable:** a causal-comparison report identifying which conclusions depend on the regulator and which are robust to it.

### Phase C — Confirm and extend the interaction findings

1. Replicate the mortality × storage-capacity and resource-abundance × storage-capacity findings with additional independent seed blocks and trajectory outcomes.
2. Re-examine concentration × cooperation across the three previously used backgrounds.
3. Test whether interaction magnitudes change with horizon and with household- versus person-weighted inequality.
4. Extend the factor set to include resource predictability, heterogeneity/concentration, mobility, monopolizability/accessibility, cooperation, sanctions, storage, mortality and birth assumptions as justified by the model.
5. Use multifactorial factorial or fractional-factorial designs that deliberately address interactions. Do not use one-factor-at-a-time as the main sensitivity strategy.
6. Treat the 27-row OA(27,13,3,2) as a main-effect screening design only. Its 27 rows cannot identify the full 289-column model containing intercept, 12 main effects and all 66 two-factor interactions. Follow-up interaction claims require adequately sized, pre-specified designs.
7. Use matched seed blocks as the independent replication units when common-random-number pairing is maintained. Report effect sizes, intervals, multiplicity handling and practical model meaning, not p-values alone.

**Deliverable:** a pre-registered experiment plan, full manifests, reproducible analysis and a limitations statement.

### Phase D — Scientific mechanism review and candidate changes

After Phases A–C, review whether the model's current assumptions are adequate for the questions it is intended to address. Candidates for explicit consideration include:
- the demographic regulator and household formation;
- household persistence, splitting, merging and kin structure;
- the definition and measurement of reserves, inequality and food insecurity;
- storage capacity, spoilage and overflow;
- sharing, sanctions and the conditions under which collective enforcement operates;
- skill variation and cultural transmission.

Do not assume that any one candidate should be changed. For every proposed scientific change, document the empirical/theoretical motivation, alternative formulations, expected consequences, falsification tests and compatibility with previous results.

Private productive property and wealth inheritance are currently explicitly prohibited in V2.0.4. Introducing them would be a deliberate scientific mechanism change and should only be considered after the baseline findings are understood. It must not be slipped into a measurement or engineering correction.

### Phase E — Validation and release decision

Retain the V2.0.5 six-layer testing model for every V2.0.6 change:
1. Unit tests.
2. API contract tests.
3. Property-based tests.
4. Integration tests.
5. Regression tests.
6. Statistical and reproducibility tests.

In addition:
- preserve V2.0.4 as the immutable comparison baseline;
- retain explicit model invariants, input validation, checkpoint/recovery and diagnostics;
- create scientific regression tests that distinguish intentional changes from accidental changes;
- verify resource accounting, event recording and seed-block reproducibility;
- publish complete experiment manifests and analysis outputs;
- report performance separately from scientific validity.

V2.0.6 should not be declared scientifically complete until its hypotheses, design, analysis, limitations and model changes (if any) have been reviewed and recorded.

## 4. Immediate priorities

The recommended order is:

1. **First:** add the missing interpretation to the measurement framework: household-weighted versus person-weighted reserve inequality.
2. **Second:** quantify the effect of the target-population regulator and household consolidation.
3. **Third:** recover and analyse full annual trajectories to test the apparent long-run levelling of inequality.
4. **Fourth:** replicate the mortality × storage and abundance × storage interactions under these improved measurements.
5. **Fifth:** decide whether scientific mechanisms should change, based on those results.

This order avoids changing the model before determining whether the current conclusions are partly measurement artefacts or consequences of the demographic regulator.

## 5. Scope and status

- V2.0.4 remains frozen and unchanged.
- V2.0.5 is the released engineering-only baseline; its engineering work does not change scientific semantics.
- This document is a research agenda, not approval to implement every candidate mechanism.
- V2.0.6 source changes are limited to additional measurements and demographic diagnostics; no scientific demographic or resource-allocation mechanism has been changed.
- The broader V3 programme remains separate.


## 6. Reserve-measurement implementation merged

The first V2.0.6 implementation task is measurement-only. It preserves the existing model transition rules and the existing `household_reserve_gini`, `top_10pct_reserve_share` and `mean_reserve_per_person` definitions for comparability.

PR #11 merged these additional annual fields:
- `person_reserve_gini`: Gini of household reserve per member, repeated once for every person in that household.
- `household_total_reserve_gini`: Gini across household total custodial reserves.
- `person_top_10pct_reserve_share`: share held by the top tenth of persons, using the per-capita reserve assigned to each person.
- `household_total_top_10pct_reserve_share`: share of all household custodial reserves held by the top tenth of households ranked by total reserve.
- `population_weighted_mean_reserve_per_person`: total household custodial reserves divided by population.

The legacy `mean_reserve_per_person` remains the unweighted mean of household per-capita reserves; it is retained unchanged and should not be interpreted as the population-weighted mean. Commons-store reserves are excluded from household distribution metrics and remain a separately accounted ledger.

These outputs describe reserve distribution, not comprehensive wealth or private property. Unit tests use unequal household sizes to demonstrate why household- and person-weighted Ginis can differ. PR #11 also adjusts the frozen-baseline regression assertion so all V2.0.4 columns must remain exactly identical while allowing additive V2.0.6 measurement fields. The change merged after corrected CI and review. Post-merge workflows passed.


## 7. Demographic transition diagnostics under review

PR #12 adds annual transition fields that distinguish natural demographic events from the artificial population regulator. It records natural births and deaths, population before and after natural change, regulator additions and removals, regulator net change, household extinctions after natural deaths and after regulator removals, regulator-created households, and final household count.

The existing annual economic observations remain pre-demographic-update. The new `demographic_*` fields describe the transition that follows those observations and moves the population into the next year. This distinction is essential when analysing long-run trajectories.

No mortality or birth probabilities, age rules, regulator rules, transition ordering, or random-number calls are changed. Initial CI identified a compatibility issue with test doubles that intentionally return no value from `update_demography()`; this was corrected by attaching transition fields only when a mapping is returned. Corrected PR CI run #50596855211 passed: 237 tests, compilation, and coverage upload; the measured five production modules retained 100% line and branch coverage. PR #12 was merged into `work/v2.0.6` as commit `ca3c94df704394b65daf939a4931ce757bcdb0e6`; its corrected CI passed 237 tests, compilation and coverage upload. PR #6 subsequently merged the completed scientific review documentation as commit `24fd94c7913a8082b17018e6f2596035e1926c3c`.

The next scientific analysis should use the combined reserve and demographic measurements to quantify regulator dependence and household consolidation before any mechanism change is proposed.
