# V2.0.5 Engineering Release Scope

**Status:** Engineering implementation complete and verified; formal tag/release publication and separate Project Library reconciliation remain outstanding  
**Baseline:** V2.0.4 frozen baseline, commit `f3af834a0f46f137d572e22b5e9e8d96129ea994`  
**Working branch:** `work/v2.0.5`

## 1. Release purpose

V2.0.5 is an engineering release. Its purpose is to improve the reliability, reproducibility, testability, observability, maintainability and measured performance of the existing Python implementation while preserving the scientific model.

V2.0.4 remains frozen. Its source, tests, experiment outputs and scientific conclusions are not to be altered in place. V2.0.5 work is developed separately from the V2.0.4 baseline.

## 2. Explicit scope boundary

### Included

- Establish reproducible performance benchmarks before attempting optimisation.
- Profile representative workloads and identify measured bottlenecks.
- Run controlled performance pilots covering 10-, 100- and 1,000-year simulation horizons.
- Improve automated testing across the six layers in section 4.
- Inventory public module interfaces and define/test their contracts.
- Make model invariants explicit and test them.
- Strengthen random-number generation and seed/stream management.
- Engineer checkpoint and recovery behaviour.
- Validate configuration and reject invalid inputs clearly.
- Improve run diagnostics and observability.
- Strengthen numerical stability, resource accounting and failure handling.
- Improve maintainability without changing scientific semantics.

### Excluded

- Changes to the underlying scientific model, rules, mechanisms, or parameter interpretation.
- Introduction of new social, demographic, ecological, economic or political mechanisms.
- New scientific hypotheses or experiments whose purpose is to change or extend model behaviour.
- The broader scientific expansion planned for V2.0.6 and the separate V3 programme.
- Migration of the repository or project to another hosting/platform arrangement; GitHub migration is expressly outside V2.0.5.

If an engineering correction appears to require a change in scientific behaviour, stop and document the issue, its evidence, alternatives and consequences. Do not silently include it as an engineering refactor. Obtain an explicit scope decision before proceeding.

## 3. Engineering objectives

1. **Benchmark first:** establish repeatable baseline measurements before optimisation.
2. **Profile before rewriting:** use profiling evidence to justify any performance work. Retain Python unless measured results establish a compelling reason for a performance-critical alternative.
3. **Preserve semantics:** demonstrate that engineering changes do not unintentionally alter model outputs or scientific rules.
4. **Make failures diagnosable:** provide useful validation errors, run diagnostics and recovery behaviour.
5. **Make runs reproducible:** control and record seeds, random streams, configurations and relevant execution metadata.
6. **Protect accounting:** test conservation/resource-accounting invariants, including extinction and zero-population edge cases.
7. **Keep interfaces explicit:** document contracts for every public module interface and exercise them automatically.

## 4. Required six-layer testing model

1. Unit tests.
2. API contract tests.
3. Property-based tests.
4. Integration tests.
5. Regression tests.
6. Statistical and reproducibility tests.

Tests should cover validation, outputs, state changes, error behaviour, resource accounting, event recording and seeded reproducibility where applicable. A passing unit suite alone is not sufficient release evidence.

## 5. Required engineering controls

- Explicit, executable model invariants.
- Deliberate random-number management, including deterministic seeded runs and documented stream handling.
- Checkpoint/recovery engineering, including safe checkpoint validation and restart equivalence tests.
- Configuration validation, including rejection of malformed, inconsistent or out-of-range settings.
- Run diagnostics and observability sufficient to identify configuration, seed, progress, failures and key run outcomes.
- Numerical and resource-accounting safeguards, with tests for boundary conditions and simultaneous household extinction.
- API inventory and contract documentation for all public module interfaces.

## 6. Benchmark and performance programme

Establish a reproducible benchmark harness and record baseline performance before making optimisation changes. The initial pilot horizons are 10, 100 and 1,000 simulated years.

For each benchmark, record at minimum:

- model version and source commit;
- workload and configuration;
- seed or seed-block identity;
- simulated horizon and relevant population/workload dimensions;
- wall-clock runtime and, where feasible, peak memory;
- environment/runtime details needed to interpret the result;
- completion/failure status and diagnostic summary.

Use fixed, documented workloads and seeds so before/after comparisons are meaningful. Profile representative runs. Optimise only measured bottlenecks and rerun the same benchmark set. Report performance changes alongside correctness and reproducibility evidence; do not trade scientific correctness for speed.

## 7. Acceptance evidence

V2.0.5 is not ready for release until:

- the benchmark harness and baseline measurements are reproducible;
- the 10-, 100- and 1,000-year pilots have documented outcomes;
- the six testing layers are implemented to an agreed, justified level and pass;
- public API contracts and model invariants are documented and tested;
- seeded repeatability and random-stream handling are demonstrated;
- checkpoint/recovery and configuration validation have automated tests;
- diagnostics are sufficient to investigate failed or interrupted runs;
- numerical/resource-accounting edge cases are tested;
- regression and statistical/reproducibility checks support preservation of scientific behaviour;
- all changes have reviewable evidence and the release record is complete.

Any acceptance criterion that cannot be met must be explicitly recorded with rationale, risk and an approved disposition; it must not be silently waived.

## 8. Implementation sequence

1. Confirm baseline identity and establish the V2.0.5 working branch.
2. Inventory the existing code, public interfaces, tests and invariants.
3. Build and run baseline benchmarks (10/100/1,000 years) before optimisation.
4. Design/implement the six-layer test structure and missing engineering controls.
5. Address correctness, reproducibility, reliability and diagnostics gaps.
6. Profile and optimise only evidence-supported bottlenecks.
7. Run full regression, statistical/reproducibility and benchmark comparisons.
8. Review release evidence and prepare the V2.0.5 release record.

## 9. Change-control rule

Every proposed change must be classified as either (a) engineering-only with demonstrated preservation of scientific semantics, or (b) a scientific/model change. Category (b) is outside V2.0.5 and must be deferred for separate consideration under V2.0.6 or the V3 programme. Preserve V2.0.4 as the immutable comparison baseline.


## 10. Progress record — input validation and unit-testing foundation

The combined input-validation and unit-testing change was developed on feature branch `work/v2.0.5-input-validation-tests` and merged through PR [#3](https://github.com/andy-sizer/social_dynamics_simulation/pull/3) into `work/v2.0.5` in squash commit `f35c2194300415d807ca306d2106f7ff62299ccd`.

Latest successful coverage-gated CI evidence:
- 228 tests passed.
- 100.00% line coverage and 100.00% branch coverage across the four production model/runner modules, validation helpers and benchmark harness.
- The coverage threshold is enforced by CI; coverage XML and JSON reports are archived.
- Python source and test compilation passed.

The implemented engineering controls now include configuration and public-input validation, a documented API contract register, Hypothesis property tests, deterministic seed/reproducibility checks, end-to-end sensitivity analysis tests, statistical seasonal-supply calibration, population/resource-ledger invariants, checkpoint integrity and restart-equivalence tests, and CLI/output validation.

The six-layer testing programme has concrete tests in each layer: unit, API contract, property-based, integration, regression/reproducibility and statistical. Remaining acceptance work is final review of the regression evidence against the frozen V2.0.4 baseline, review of the new benchmark results and confirmation that the benchmark harness remains within an acceptable performance envelope. V2.0.5 must not be declared complete until those reviews are recorded and the engineering release record is reconciled.


## 11. Initial performance baseline recorded

The 10/100/1,000-year benchmark workflow passed on the API-contract feature branch. For the standard population-200 workload (40 households, 10 camps; three repeats), median times were 0.180 s, 1.750 s and 14.156 s respectively. Median Python-traced peak allocations were 0.08, 0.20 and 1.07 MiB. The report is retained in Actions artifact `v2-0-5-baseline-benchmarks` (ID `17312829793`). These figures are a reference baseline, not a target or guarantee, and traced allocations are not total process memory.

## 12. API contract and testing expansion

PR #4 adds a public API contract register, Hypothesis property tests, sensitivity/targeted-runner input hardening, analysis-table validation, explicit population invariants, restart-equivalence tests, integration/statistical tests and benchmark input validation. The latest coverage-gated CI passed 228 tests with 100.00% line and branch coverage across all five measured modules, and archived coverage reports. The updated 10/100/1,000-year benchmark is being checked before merge.


The benchmark was rerun after the population-invariant diagnostic was kept off the annual hot path. The second run passed with median times of 0.140 s, 1.315 s and 10.825 s for 10, 100 and 1,000 years respectively (population 200, three repeats). Median traced allocations were 0.08, 0.20 and 1.07 MiB. Artifact ID: `17313273577`. This is a separate hosted-runner session, not a controlled A/B speed comparison.


## 13. API contracts and testing expansion merged

PR [#4](https://github.com/andy-sizer/social_dynamics_simulation/pull/4) was squash-merged into `work/v2.0.5` in commit `a946f63870a7900a649b81ef108e82003b41fcad`. Pre-merge verification passed 228 tests, 100% line and branch coverage across five modules, Python compilation, and the updated benchmark workflow. Post-merge Python CI and benchmark workflows are pending on the merge commit.


Post-merge verification on commit `a946f63870a7900a649b81ef108e82003b41fcad` succeeded: Python CI passed all 228 tests with 100% line and branch coverage, compilation passed and coverage artifacts were uploaded. The 10/100/1,000-year benchmark workflow also passed; post-merge median times were 0.134 s, 1.254 s and 10.579 s respectively (population 200, three repeats). Benchmark artifact ID: `17313124275`.


## 14. Frozen-baseline regression check

PR #5 adds an exact seeded-output comparison against the frozen V2.0.4 source commit `f3af834a0f46f137d572e22b5e9e8d96129ea994` for three fixed seeds, plus a Config schema comparison. CI fetches full Git history and loads the baseline source directly from the commit; it is not duplicated in the active source tree. The test is pending CI verification.


## 15. Frozen V2.0.4 regression suite merged

PR [#5](https://github.com/andy-sizer/social_dynamics_simulation/pull/5) was squash-merged into `work/v2.0.5` in commit `7305a0f99f9ce8785062cbd93860afb2a30e9ba9`. The pre-merge CI run passed 232 tests, 100% line/branch coverage and compilation; all three exact seeded-output comparisons matched the frozen V2.0.4 source. Post-merge Python CI is pending.


## 16. Engineering acceptance status

The V2.0.5 engineering scope has been implemented and merged into `work/v2.0.5`. Final verification on the merge history passed 232 tests, 100% line and branch coverage across five measured modules, Python compilation and exact seeded-output regression against the frozen V2.0.4 source for three seeds. The post-merge 10/100/1,000-year benchmark workflow also passed.

The dedicated release record is `docs/release-notes/V2_0_5_RELEASE_NOTES.md`. No scientific model changes were made. V2.0.4 remains frozen.

Remaining work is publication/administrative rather than additional model engineering: create and verify the formal V2.0.5 tag/release, and reconcile the separate Project Library Markdown documents. The GitHub connector actions available in this workflow do not provide tag/release creation, and the earlier Library write failures have not been retried.
