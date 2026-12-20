# V2.0.6 Evidence Register — Initial Review

**Status:** Initial evidence review; findings are provisional research prompts, not accepted scientific conclusions.  
**Source baseline:** V2.0.4 scientific model; V2.0.5 engineering branch.  
**Benchmark workload:** population 200, 40 initial households, 10 initial camps, four seasons/year, three repeats, base seed 20261120, seed increment 7919.

| ID | Observation | Evidence | Interpretation | Limitation / alternative explanation | V2.0.6 follow-up |
|---|---|---|---|---|---|
| OBS-001 | Reserve Gini rises between 10 and 100 years, then changes less by 1,000 years. | Benchmark artifact 17313124275; final Ginis: 10y mean 0.1428, 100y 0.2355, 1,000y 0.2403. | Possible long-run levelling. | Only three seeds; final values only; not proof of equilibrium; stochastic paths may differ. | Export annual trajectories, expand seed blocks and test convergence/drift. |
| OBS-002 | Population remains 200 while household count declines. | Same artifact; 100y: 32–37 households; 1,000y: 22–23 households. | Household consolidation may affect measured inequality. | Outcomes reflect both household extinction and fixed-target regulation. | Separate births/deaths from regulator additions/removals; compare regulator regimes. |
| OBS-003 | Inequality metric is unweighted across households. | Source `social_dynamics.py`: household reserve divided by household members, then Gini applied to household list; top share selects household observations. | This measures dispersion among household per-capita reserves, not inequality among individuals. | A person-weighted metric could yield a different distribution; reserve is only a food-stock proxy. | Report household-weighted, person-weighted and total-reserve concentration separately. |
| OBS-004 | Annual result row precedes demographic update. | Source `run_one`: append annual row, then call `update_demography()`. | Endpoint labels should be interpreted as pre-demographic-update state for that year's transition. | Small timing mismatch may matter when comparing event counts and population. | Document time convention; consider explicit beginning/end-of-year measures. |
| OBS-005 | Runtime scales approximately linearly with horizon for fixed population. | Benchmark artifact: medians 0.134s, 1.254s, 10.579s for 10, 100, 1,000 years. | No obvious performance anomaly at this workload; roughly proportional scaling. | Three repeats, hosted runner, one population size; no controlled hardware comparison. | Extend workload matrix by population, households, camps and horizon; profile only if justified. |
| OBS-006 | Python-traced peak allocation grows with horizon. | Medians 88,541; 204,851; 1,128,062 bytes for 10, 100, 1,000 years. | Consistent with retaining annual result rows; no abrupt growth signal. | tracemalloc is not total process RSS; only three horizons and one population. | Measure RSS/peak memory and scaling across larger population/horizon workloads if needed. |
| OBS-007 | Mortality × storage and abundance × storage interactions were previously material. | V2.0.4 analysis report; targeted 3×3 designs, 30 common seed blocks, three backgrounds. | Interactions mean main-effect-only interpretations are incomplete. | Only three preselected pairs; results are model- and range-specific. | Replicate with trajectory and person-weighted outcomes; expand pre-specified interaction design. |
| OBS-008 | OA screening cannot identify every pairwise interaction. | V2.0.4 rank diagnostic: 27 rows; 289 columns for intercept + 12 main effects + 66 interactions; rank 27. | OA is a screening design, not a complete interaction model. | Selected targeted experiments address only selected pairs. | Use adequately sized factorial/fractional-factorial follow-ups with alias structure declared. |
| OBS-009 | CI reports Node/tooling deprecation and cache warnings, but tests pass. | Workflow logs: Node 20 action deprecation notices; Node package deprecations; benchmark cache save race. | Maintenance noise, not scientific-model failure. | Hosted runner environment may change. | Track separately as CI maintenance; do not mix into scientific V2.0.6 changes. |

## Verification facts

- Post-merge Python CI run 50499002995 on commit `7305a0f99f9ce8785062cbd93860afb2a30e9ba9`: 232 tests passed in 29.38 seconds.
- Coverage artifact 17314261360: 1,093 statements and 416 branches measured across five production modules; all covered (100% line and branch coverage).
- Exact seeded-output regression against frozen V2.0.4 passed for seeds 101, 202 and 303; Config schema comparison passed.
- Benchmark artifact 17313124275 was produced on commit `a946f63870a7900a649b81ef108e82003b41fcad`. Comparing that commit with the test commit shows only CI workflow, documentation and regression-test additions; no production model source changed between those commits.
- Benchmark artifact and coverage artifact are GitHub Actions artifacts with 90-day retention (scheduled expiry 19 March 2027).
- 100% coverage is limited to the five measured production modules; it is not proof that all scientific behaviours, all possible configurations or all hypotheses have been tested.
- Benchmark times are reference measurements on one hosted-runner environment, not guarantees or controlled speedup claims.


| OBS-010 | V2.0.6 now has a proposed measurement-only extension separating household- and person-weighted reserve inequality. | PR #11 adds person-weighted per-capita Gini/top share, household-total reserve Gini/top share, and population-weighted mean reserve per person; tests use unequal household sizes and an empty-population edge case. | Measurement clarification without changing demographic, resource-allocation or sharing mechanisms. | Merged in PR #11 after CI and review. Metrics cover household custodial reserves; they are not comprehensive wealth, and commons-store reserves are excluded from household distributions. | Verify full CI and frozen V2.0.4 seeded regression; then use these measures in trajectory and regulator experiments. |


| OBS-011 | V2.0.6 now instruments the annual demographic transition separately from the annual economic observation. | PR #12 adds natural births/deaths, regulator additions/removals, population before/after natural change and regulation, household extinctions at both stages, regulator-created households, and final household count. Corrected PR CI run #50596855211 passed 237 tests and compilation. | Makes the regulator's contribution observable without changing the demographic mechanism. | Economic rows remain pre-demographic-update; demographic fields describe the following transition. Instrumentation does not establish that the regulator is realistic or desirable. PR #12 remains open and unmerged. | After review/merge, analyse replicated long-horizon trajectories and quantify regulator/household-consolidation contributions before proposing mechanism changes. |


## Updated verification record — 20 December 2026

- PR #11 merged as commit `e83bb2115f51cfa2422e20285d53dc094fba0d22`; reserve-measurement additions are part of `work/v2.0.6`.
- PR #12 corrected head commit: `eaffe063efbb12eb750a25001568fab6be03e113`.
- Corrected PR CI run #50596855211: success; 237 tests passed in 32.27 seconds; Python compilation passed; coverage upload succeeded. The five measured production modules retained 100% line and branch coverage.
- An earlier CI attempt exposed a compatibility issue with test doubles whose `update_demography()` intentionally returns `None`. The implementation was corrected to preserve that contract; the corrected PR run passed.
- PR #12 is open, non-draft and mergeable, but has not been merged.
