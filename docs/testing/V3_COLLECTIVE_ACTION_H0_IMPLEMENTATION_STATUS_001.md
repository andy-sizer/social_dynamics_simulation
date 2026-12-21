# V3 Collective-Action H0 Implementation Status 001

**Status:** Initial implementation in review  
**Target integration branch:** `v3.0.1`  
**Implementation branch:** `v3.0.1-collective-action-h0-implementation`  
**Pull request:** [#50 — Implement deterministic explicit-input collective-action H0](https://github.com/andy-sizer/social_dynamics_simulation/pull/50)  
**Baseline commit:** `b73fc0b1bdcf5e1f75ff106ff85188f1733de50d` (PR #49 merge)  
**Latest verified implementation commit:** `734f5c5dd9b4227136817a82671fc1fff3a1a5ae`

## 1. Approved scope

PR #49 was reviewed and merged by the user. The merged H0 design, API contract and test matrix are the approved baseline for a deterministic explicit-input representation. This does not approve endogenous group formation, mobilisation, participation, coordination, leadership, hierarchy, enforcement, or success mechanisms.

## 2. Implemented in PR #50

- Frozen dataclasses for actors, interest groups, memberships, claims, episodes, participation, commitments, contributions, coordination events, outcomes and distribution records.
- Explicit actor-ID declaration and reference validation.
- Validation of identifiers, uniqueness, references, non-negative integer ticks, half-open intervals, finite numeric values, typed quantities and event sequence uniqueness.
- Immutable ledger construction with canonical ordering.
- Deterministic descriptive summary counts and explicit missing-distribution coverage counts.
- Focused unit/API and Hypothesis property tests.
- Dedicated GitHub Actions workflow for Ruff, focused tests, branch coverage and compilation.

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

All three GitHub Actions workflows completed successfully on the latest implementation commit `734f5c5dd9b4227136817a82671fc1fff3a1a5ae`:

- [Repository Python CI — run 50776160902](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50776160902): tests and Python compilation completed successfully.
- [Python Code Quality — run 50776160921](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50776160921): Ruff lint and formatting checks passed.
- [V3 Collective Action H0 CI — run 50776161662](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50776161662): focused H0 lint/format, API and property tests, and compilation passed.

The current workflow results establish a clean automated run for the PR head. The earlier focused run on commit `cf0958aaed9461fdc1124523f9ccca897e844c59` recorded 52 tests and 94.60% combined line/branch coverage; those numerical coverage figures are historical and are not asserted for the current head. No local test execution is claimed.

Passing CI does not close the incomplete obligations in section 4. The implementation remains a prototype pending review of the representation choices and the outstanding contract/test coverage.

## 6. Non-goals and isolation

- No RNG is used.
- No resource pool or resource-accounting API is introduced.
- No V1/V2 code or frozen model behaviour is changed.
- No existing V3 registry is passed into or mutated by the H0 module.
- No simulation behaviour is generated; the module validates, preserves and summarises scenario-supplied records only.
