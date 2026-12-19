# Social Dynamics Simulation — V2.0.5 Engineering Release Notes

**Release type:** Engineering-only release candidate  
**Scientific model baseline:** V2.0.4, frozen at `f3af834a0f46f137d572e22b5e9e8d96129ea994`  
**Working branch:** `work/v2.0.5`  
**Status:** Engineering work merged and post-merge verification passed; formal tag/release publication remains outstanding.

## Summary

V2.0.5 strengthens reliability, reproducibility, validation, testing, diagnostics and benchmark evidence for the existing Python implementation. It does not introduce or alter scientific mechanisms, parameter interpretations or intended model behaviour.

## Merged engineering changes

| Pull request | Merge commit | Change |
|---|---|---|
| [#3](https://github.com/andy-sizer/social_dynamics_simulation/pull/3) | `f35c2194300415d807ca306d2106f7ff62299ccd` | Shared input validation, unit-test foundation, coverage measurement |
| [#4](https://github.com/andy-sizer/social_dynamics_simulation/pull/4) | `a946f63870a7900a649b81ef108e82003b41fcad` | API contracts, Hypothesis property tests, integration/statistical/recovery tests, explicit invariants, benchmark validation and enforced coverage |
| [#5](https://github.com/andy-sizer/social_dynamics_simulation/pull/5) | `7305a0f99f9ce8785062cbd93860afb2a30e9ba9` | Exact seeded-output regression against the frozen V2.0.4 source |

## Engineering controls delivered

- Validate all declared configuration fields, public model arguments, seeds, random-number generators, statistics inputs, experiment settings, CLI values, analysis tables, checkpoint data, manifests, failure records and output destinations.
- Document public API contracts for the core model, sensitivity runner, targeted-interaction runner and benchmark harness.
- Add Hypothesis property-based testing for integer domains, seed schedules and Gini scale invariance.
- Add unit, API-contract, property-based, integration, regression/reproducibility and statistical tests.
- Add `Population.validate_state()` for person/household membership, ID, demographic and resource-ledger invariants.
- Harden atomic JSON persistence, checkpoint integrity and resume behaviour.
- Verify interrupted sensitivity runs reproduce uninterrupted annual outputs; verify targeted resume retries only missing simulations.
- Keep invariant diagnostics off the normal annual hot path.
- Enforce 100% line and branch coverage in CI across five measured modules; archive coverage XML/JSON reports.

## Verification

Post-merge Python CI on the V2.0.5 merge history passed:

- **232 automated tests passed.**
- **100.00% line coverage and 100.00% branch coverage** across the benchmark harness, validation helpers, core model, sensitivity runner and targeted-interaction runner.
- Python source and test compilation passed.
- All three fixed-seed annual-result comparisons matched the immutable V2.0.4 source exactly, and the Config field schema matched.

The 10/100/1,000-year benchmark workflow passed after the invariant hot-path review. Post-merge median observations for population 200, three repeats:

| Simulated years | Median runtime | Median Python-traced peak allocation |
|---:|---:|---:|
| 10 | 0.134 s | 0.08 MiB |
| 100 | 1.254 s | 0.20 MiB |
| 1,000 | 10.579 s | 1.08 MiB |

These are reference measurements from a GitHub-hosted runner, not guarantees or controlled A/B speedup claims. `tracemalloc` does not measure total process RSS.

## Evidence and documentation

- [Input validation and coverage record](../testing/INPUT_VALIDATION_AND_COVERAGE.md)
- [Public API contract register](../testing/API_CONTRACTS.md)
- [Frozen V2.0.4 regression baseline](../testing/REGRESSION_BASELINE.md)
- [V2.0.5 engineering scope](V2_0_5_ENGINEERING_SCOPE.md)
- Post-merge benchmark artifact: [Actions artifact 17313124275](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50498581641)
- Coverage and test report artifact: uploaded by post-merge Python CI run [50499002995](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50499002995)

## Outstanding publication steps

1. Create and verify the formal V2.0.5 Git tag and GitHub release against the approved `work/v2.0.5` merge history.
2. Reconcile the separate Project Library copies of the authoritative Markdown documents.

The GitHub repository documentation is current. The separate Project Library has not been updated because the prior Library write attempts repeatedly failed; no further write has been attempted.
