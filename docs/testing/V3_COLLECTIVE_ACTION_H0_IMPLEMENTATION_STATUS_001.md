# V3 Collective-Action H0 Implementation Status 001

**Status:** Initial implementation in review  
**Target integration branch:** `v3.0.1`  
**Implementation branch:** `v3.0.1-collective-action-h0-implementation`  
**Pull request:** [#50 — Implement deterministic explicit-input collective-action H0](https://github.com/andy-sizer/social_dynamics_simulation/pull/50)  
**Baseline commit:** `b73fc0b1bdcf5e1f75ff106ff85188f1733de50d` (PR #49 merge)  
**Latest implementation commit:** `b9cdde45f237b14cac7989aef8a5a117b37bd281`

## 1. Approved scope

PR #49 was reviewed and merged by the user. The merged H0 design, API contract and test matrix are the approved baseline for a deterministic explicit-input representation. This does not approve endogenous group formation, mobilisation, participation, coordination, leadership, hierarchy, enforcement, or success mechanisms.

## 2. Implemented in PR #50

- Frozen dataclasses for actors, interest groups, memberships, claims, episodes, participation, commitments, contributions, coordination events, outcomes and distribution records.
- Explicit actor-ID declaration and reference validation.
- Validation of identifiers, uniqueness, references, non-negative integer ticks, half-open intervals, finite numeric values, typed quantities and event sequence uniqueness.
- Immutable ledger construction with canonical ordering.
- Deterministic descriptive summary counts and explicit missing-distribution coverage counts.
- Focused unit/API and Hypothesis property tests, including generated checks for unknown actor references, duplicate same-tick event sequences, typed contribution values/units, and explicit distribution values.
- A cross-module isolation test snapshots the existing group/party, relationship, interaction-evidence and observation-evidence registries before and after H0 ledger construction and summary generation; it verifies that those registries remain unchanged.
- Dedicated GitHub Actions workflow for Ruff, focused tests, branch coverage and compilation.
- Non-gating deterministic scale benchmark for validation, ledger construction, summary generation and peak traced Python allocation at configurable actor counts.

## 3. Representation choices made explicit for review

The design/API documents left several operational details open. The prototype currently makes these choices:

1. All interval records use positive-duration half-open intervals `[start_tick, end_tick)`; a null end means ongoing.
2. Coordination, outcome and distribution records may be recorded at the episode end tick as terminal-boundary records.
3. Status, event-type, contribution-type and effect-type labels are opaque non-empty strings. No behavioural state machine or ontology is imposed.
4. Actor IDs are explicitly declared in `H0Scenario.actor_ids`; H0 does not query or mutate the group registry.
5. Quantified values accept finite integers/floats with explicit units. No conversion or aggregation across units/types is performed.
6. Summary outputs are descriptive counts only. Absence of distribution records is surfaced as a coverage gap, not interpreted as equality or zero effect.

These are implementation-level conventions, not causal or institutional assumptions. They should be reviewed before the PR is promoted.

## 4. Known incomplete contract/test-matrix obligations

The initial implementation does not yet close every row of the approved test matrix:

- A formal episode status/event transition consistency policy is not implemented because the accepted design does not define a status vocabulary or state machine.
- Commitment-to-delivery linkage and partial delivery reconciliation are not yet modelled as explicit linked records.
- Comprehensive property-based generation for all references, event sequences, contribution units, missingness and atomicity is not complete.
- Cross-module integration tests proving read-only isolation against existing group/party, relationship and observation registries remain outstanding.
- The current tests do not establish empirical validity or validate any causal mechanism.

These gaps must remain visible; they must not be represented as passing requirements. The first four are candidates for subsequent contract clarification or implementation work, not grounds to invent causal rules in H0.

## 5. Verification status

Latest H0-specific verification is green at implementation commit `b9cdde45f237b14cac7989aef8a5a117b37bd281`:

- [V3 Collective Action H0 CI — run 50814268811](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50814268811): Ruff lint/format, focused API/property tests, benchmark and compilation all passed. **60 H0 tests passed** in 3.35 seconds. H0 line/branch coverage is **94.47%** (328 statements, 106 branches; 11 statements and 11 branch paths remain uncovered).
- [Python Code Quality — run 50814268977](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50814268977): passed.
- Full [Repository Python CI — run 50814268872](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50814268872) and the corresponding push-triggered run 50814258065 were still in progress at the time of this document update. A preceding run, [50813892967](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50813892967), passed all 477 tests with 100.00% line and branch coverage after the coverage target was corrected, but it predates the latest five test additions.

The full Python CI coverage command now measures `benchmarks.run_baseline` explicitly rather than the entire `benchmarks` package. This prevents the V3-only H0 benchmark from being treated as uncovered V2.0.5 code while preserving the 100% V2.0.5 line/branch coverage gate. The earlier failure was a coverage-scope collision, not a failing test or a defect in V2.0.5.

The H0 benchmark completed at 100, 1,000 and 5,000 actors (three repetitions):

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.72 ms | 1.43 ms | 0.007 ms | 37,360 bytes |
| 1,000 | 8,200 | 6.76 ms | 14.91 ms | 0.032 ms | 381,688 bytes |
| 5,000 | 41,000 | 40.23 ms | 83.40 ms | 0.135 ms | 2,777,440 bytes |

These are deterministic data-layer engineering measurements from the GitHub Actions runner, not simulation runtime benchmarks. They suggest approximately input-proportional validation/build scaling over the measured range; they do not establish asymptotic behaviour or predict whole-simulation performance. No long-horizon or population-scale social simulation experiment has been executed, so no emergent behavioural patterns or empirical validity conclusions can be drawn.

The new isolation test verifies that H0 build/summary operations leave the four exercised existing V3 registries unchanged. This is a focused read-only isolation check, not proof of isolation from every current or future module. Passing CI does not close the remaining obligations in section 4, especially formal status/event consistency, commitment-to-delivery reconciliation, exhaustive property generation and broader integration coverage. The implementation remains a prototype pending review of representation choices and outstanding contract/test coverage. No local test execution is claimed.

## 6. Non-goals and isolation

- No RNG is used.
- No resource pool or resource-accounting API is introduced.
- No V1/V2 code or frozen model behaviour is changed.
- No existing V3 registry is passed into or mutated by the H0 module.
- No simulation behaviour is generated; the module validates, preserves and summarises scenario-supplied records only.
