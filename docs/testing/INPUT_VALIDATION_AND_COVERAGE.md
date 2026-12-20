# V2.0.5 Input Validation and Test Coverage Plan

## Scope

This is one V2.0.5 engineering change: reject invalid data at program boundaries and build a systematic unit-testing foundation. It does not add scientific mechanisms or change intended model behaviour.

Validation must cover:
- Configuration objects, including field types, finite numeric values, permitted ranges and cross-field constraints.
- Public model function arguments, including random-number generator and seed inputs.
- Numeric sequences and derived-statistic inputs.
- Command-line arguments and output destinations.
- Experiment-design inputs, checkpoint metadata and persisted result data as those interfaces are brought under test.

Invalid inputs should fail early with clear `ValueError` messages, before simulation state is mutated or expensive work begins. Do not silently coerce malformed values or substitute defaults for invalid user-supplied data.

## Coverage: what “full” means

- **Line coverage:** every executable statement in the in-scope Python modules is executed by at least one test.
- **Branch coverage:** every decision outcome (true/false, and each relevant alternative) is exercised.
- **Behavioural assertions:** tests verify results, state changes, accounting invariants, error behaviour and reproducibility. A high coverage percentage alone does not establish correctness.

CI now reports line and branch coverage using pytest-cov. Initially this is measurement-only: no arbitrary threshold is imposed before the current baseline is known.

## Target before V2.0.6

Aim for 100% line and branch coverage of the supported production Python modules and validation helpers, with documented, justified exclusions only for genuinely unreachable defensive code or environment-specific integration boundaries. Test modules and generated code are not included in the production-code denominator.

The six-layer V2.0.5 testing model remains in force:
1. Unit tests
2. API contract tests
3. Property-based tests
4. Integration tests
5. Regression tests
6. Statistical/reproducibility tests

Coverage is one quality measure within this programme, not a replacement for the six layers.

## Current status

- Shared configuration validation covers every declared Config field, field types, finite numeric values, permitted ranges and cross-field constraints. Mutable Config objects are revalidated at model execution boundaries.
- Public model inputs are checked, including seeds, NumPy random-number generators, statistic inputs and overflow-decay parameters.
- The core model CLI, sensitivity runner and targeted-interaction runner validate counts, population sizes, seeds and output destinations before expensive work or output creation. Small-population configurations are constructed with internally consistent household and camp counts.
- Sensitivity checkpoints validate study identity, run metadata, record types, row counts, column schema, annual-year completeness and finite numeric payloads. Resume manifests and failure-history files are also checked.
- Targeted-interaction checkpoints are integrity-checked; tests cover successful execution and resumption, corrupt checkpoints, failed simulations and incomplete-study status.
- The test suite now exercises model demography, resource sharing, social sanctions, extinction accounting, CLI entry points, experiment design, sensitivity summaries, plotting, checkpoint recovery, reproducibility and error paths.
- Latest successful verification before expanding the coverage denominator to include the benchmark harness: **222 tests passed; 100.00% line coverage and 100.00% branch coverage** across all four production model/runner modules. Python source and test compilation passed.
- The only coverage exclusion is the defensive missing-cell outcome in targeted interaction contrasts. A complete study is required to contain all nine cells for each pair/background; missing simulations mark the study incomplete and stop before contrast calculation. This logically unreachable branch is explicitly annotated with a narrow no-branch directive and explained in the source. The final CI run confirmed 100% line and branch coverage with that documented exclusion.
- The latest measured coverage is not a substitute for the six-layer test programme. API contract, property-based, broader integration, regression and statistical/reproducibility testing still need explicit completion and review before V2.0.5 is declared complete.

- The feature work was merged by squash into `work/v2.0.5` in commit `f35c2194300415d807ca306d2106f7ff62299ccd` (PR #3). Both post-merge Python CI and the 10/100/1,000-year benchmark workflow completed successfully on the merge commit.
- V2.0.4 remains frozen. This work is an engineering change only and does not alter scientific mechanisms or intended model behaviour.


## Additional engineering work underway — API contracts and deeper testing

A second feature branch, `work/v2.0.5-api-contract-tests`, is under review in [PR #4](https://github.com/andy-sizer/social_dynamics_simulation/pull/4).

The branch adds:
- A public Python API contract register at `docs/testing/API_CONTRACTS.md`, covering core model, sensitivity and targeted-interaction interfaces.
- Signature stability and behaviour tests for those interfaces.
- Hypothesis property-based tests for integer domains, seed scheduling, Gini scale invariance and supported orthogonal-array designs.
- Stronger validation of experiment factor names, duplicates, design-matrix dimensions and levels, design-row lengths, run counts, seeds, analysis DataFrames and plotting destinations.
- Targeted-interaction pair/background/level validation and cleanup of failed atomic JSON writes.
- Integration tests spanning the multifactorial design, simulation execution, summary tables and paired seed-block contrasts.
- A deterministic statistical check that seasonal lognormal supply draws recover their configured mean.
- Benchmark harness input validation and correct internally consistent household/camp sizing for very small populations.

The first CI attempts exposed and corrected several genuine defects: strict class-identity checks rejected equivalent Config objects loaded in isolated module namespaces; the targeted atomic JSON writer emitted a literal backslash-n; and a test fixture initially violated the runner's minimum replicate count. Population-state validation also exposed stale household membership in a deliberately corrupted-state test; demographic updates now reconcile those stale references before reserve accounting. Restart-equivalence tests now compare resumed sensitivity output with an uninterrupted run. The coverage denominator has been expanded to include the benchmark harness; that broader latest CI run is still pending.


## Initial performance baseline

The V2.0.5 benchmark workflow completed successfully on feature-branch commit `f622ee2d489572d94885a927a989bdcdaba15768`. Workload: population 200, 40 households, 10 camps, four seasons per year, three repeats per horizon, fixed seed schedule; GitHub-hosted Linux runner, CPython 3.13.18.

| Simulated horizon | Median wall time | Median Python-traced peak allocation |
|---:|---:|---:|
| 10 years | 0.180 s | 0.08 MiB |
| 100 years | 1.750 s | 0.20 MiB |
| 1,000 years | 14.156 s | 1.07 MiB |

These are a reproducible initial reference, not a performance guarantee or comparison with another implementation. `tracemalloc` does not measure total process RSS. The JSON report is retained as the GitHub Actions artifact `v2-0-5-baseline-benchmarks` (artifact ID `17312829793`).

The benchmark harness was subsequently hardened to validate CLI/programmatic inputs and to support valid small-population configurations. Its updated run is included in the current PR verification.


## Explicit model-state invariants

The core `Population.validate_state()` diagnostic now checks:
- Every individual belongs to exactly one extant household.
- Household member lists contain unique, valid individual IDs; every member points back to the owning household.
- Household stores and commons/overflow/spoilage ledgers are finite and non-negative (allowing only a tiny floating-point tolerance for household stores).
- Ages, skills, camp IDs and next-ID counters remain within their valid domains.
- Household membership is reconciled against extant individuals during demographic updates before extinct-household reserve accounting. This is a defensive repair for inconsistent state and leaves valid state unchanged.

The validator runs after population construction and is also called explicitly by tests and diagnostics after demographic updates. To avoid imposing a full population scan on every simulated year, normal demographic updates avoid the full diagnostic scan; the defensive member-list reconciliation is restricted to non-standard people mappings, leaving the ordinary built-in dictionary path untouched. Dedicated tests deliberately corrupt each invariant to verify early, informative failure. This is an engineering safeguard; it does not introduce a new demographic or resource-allocation rule.


The Python CI workflow now enforces—not merely reports—100% line and branch coverage across the model, validation helpers, experiment runners and benchmark harness. It also archives `coverage.xml` and `coverage.json` as a 90-day Actions artifact for each CI run.


## Post-invariant benchmark rerun

After moving full invariant diagnostics off the annual hot path and restricting defensive membership reconciliation to non-standard people mappings, the benchmark workflow passed again on commit `f34444ebdd86b5cd2957336d26834a11ff09760f`.

| Simulated horizon | Median wall time | Median Python-traced peak allocation |
|---:|---:|---:|
| 10 years | 0.140 s | 0.08 MiB |
| 100 years | 1.315 s | 0.20 MiB |
| 1,000 years | 10.825 s | 1.07 MiB |

The report is retained as Actions artifact `v2-0-5-baseline-benchmarks` (ID `17313273577`). These figures are observations from a separate hosted-runner session, not a controlled A/B comparison; do not interpret the difference from the earlier baseline as a proven speedup. The important engineering outcome is that the invariant diagnostic is available and tested without imposing a full state scan on every simulated year.


## Merge record

PR [#4](https://github.com/andy-sizer/social_dynamics_simulation/pull/4) was squash-merged into `work/v2.0.5` in commit `a946f63870a7900a649b81ef108e82003b41fcad`. Pre-merge verification passed: 228 tests, 100.00% line and branch coverage across five modules, Python compilation, and the 10/100/1,000-year benchmark workflow. Post-merge Python CI and benchmark workflows have been triggered on the merge commit and are awaiting final confirmation.


## Post-merge verification

On merge commit `a946f63870a7900a649b81ef108e82003b41fcad`, post-merge Python CI completed successfully: **228 tests passed, 100.00% line and branch coverage across all five measured modules**, compilation passed, and the coverage reports were uploaded. The post-merge benchmark workflow also completed successfully.

Post-merge median benchmark observations (population 200, three repeats) were 0.134 s at 10 years, 1.254 s at 100 years and 10.579 s at 1,000 years. Median Python-traced peak allocations were 0.08, 0.20 and 1.08 MiB. Artifact: `v2-0-5-baseline-benchmarks`, ID `17313124275`. As before, these are reference measurements from a hosted runner, not performance guarantees.


## Final post-merge regression verification

After PR #5 merged, Python CI passed again on commit `7305a0f99f9ce8785062cbd93860afb2a30e9ba9`: **232 tests passed, 100.00% line and branch coverage across all five measured modules**, compilation passed, and coverage reports were uploaded. The exact frozen-V2.0.4 output comparisons passed in this post-merge run.
