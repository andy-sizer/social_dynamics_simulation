# V3 Collective-Action H0 Implementation Status 001

**Status:** Initial implementation in review  
**Target integration branch:** `v3.0.1`  
**Implementation branch:** `v3.0.1-collective-action-h0-implementation`  
**Pull request:** [#50 — Implement deterministic explicit-input collective-action H0](https://github.com/andy-sizer/social_dynamics_simulation/pull/50)  
**Baseline commit:** `b73fc0b1bdcf5e1f75ff106ff85188f1733de50d` (PR #49 merge)  
**Latest verified source/test state:** source commit `09b2f9f34be10904f1c86e43004237baf16132a0`; test commit `d1a3e0eaf7e6b23e31fc5ceafba9343f8a3106a2`; subsequent documentation/workflow commits are on the same PR branch.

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
- Contributions now support an optional explicit `commitment_id`; validation requires the linked commitment to exist and match the contribution's episode and actor. This records a declared relationship only. Quantitative reconciliation of promised versus delivered amounts, partial-delivery arithmetic, and multiple-delivery aggregation remain unresolved and are not inferred.
- Property-based coverage has been extended for episode terminal-boundary records and half-open contribution timing, alongside the existing generated checks. The full reference-family, malformed-input, missingness and atomicity matrix is still not exhaustive.
- A focused integration test snapshots and verifies four existing V3 registries (group/party, relationship, interaction evidence and observation evidence). Broader cross-module and public-interface integration coverage remains outstanding.
- The current tests do not establish empirical validity or validate any causal mechanism.

These gaps must remain visible; they must not be represented as passing requirements. The first four are candidates for subsequent contract clarification or implementation work, not grounds to invent causal rules in H0.

## 5. Verification status

Latest H0-specific verification is green at PR head `e2a9d108fd4d390354ce027a20428a0c67b0edff` (the H0 workflow ran against this exact PR merge candidate):

- [V3 Collective Action H0 CI — run 50845524210](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50845524210): Ruff lint/format, focused API/property tests, benchmark and compilation all passed. **66 H0 tests passed** in 4.52 seconds. H0 line/branch coverage is **95.32%** (337 statements, 112 branches; 10 statements and 11 branch paths remain uncovered).
- [Python Code Quality — run 50845516831](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50845516831): passed.
- Full [Repository Python CI — run 50845524229](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50845524229): **488 passed** in 26.57 seconds; compilation and coverage-artifact upload passed; the selected V2.0.5 modules retained **100.00% line and branch coverage** (719 statements, 272 branches).

The full Python CI coverage command measures `benchmarks.run_baseline` explicitly rather than the entire `benchmarks` package. This prevents the V3-only H0 benchmark from being treated as uncovered V2.0.5 code while preserving the 100% V2.0.5 line/branch coverage gate. The earlier failure was a coverage-scope collision, not a failing test or a defect in V2.0.5.

The H0 benchmark completed at 100, 1,000 and 5,000 actors (three repetitions):

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.98 ms | 1.95 ms | 0.015 ms | 37,360 bytes |
| 1,000 | 8,200 | 9.53 ms | 22.74 ms | 0.037 ms | 381,688 bytes |
| 5,000 | 41,000 | 50.69 ms | 102.68 ms | 0.163 ms | 2,777,440 bytes |

These are deterministic data-layer engineering measurements from the GitHub Actions runner, not simulation runtime benchmarks. They suggest approximately input-proportional validation/build scaling over the measured range; they do not establish asymptotic behaviour or predict whole-simulation performance. No long-horizon or population-scale social simulation experiment has been executed, so no emergent behavioural patterns or empirical validity conclusions can be drawn.

The new isolation test verifies that H0 build/summary operations leave the four exercised existing V3 registries unchanged. This is a focused read-only isolation check, not proof of isolation from every current or future module. Passing CI does not close the remaining obligations in section 4, especially formal status/event consistency, quantitative commitment-to-delivery reconciliation, exhaustive property generation and broader integration coverage. The full Repository Python CI passed on the code/test PR head `e2a9d108fd4d390354ce027a20428a0c67b0edff`. A subsequent status-document-only commit does not alter the tested Python source or tests. The implementation remains a prototype pending review of representation choices and outstanding contract/test coverage. The latest source/test commits have been pushed to the PR branch; their CI results must be checked before treating the changes as verified. No local test execution is claimed.

## 6. Further synthetic-scenario and property coverage added

Follow-on test commits 0bc6003bc50937be23f73433e7a26eae7998aec3, 8c75136475b68bd38166480239fe2199f8614633 and 078e0f3e809dc32f7bb22e606a54180c7a064116 add:
- A persistent interest group with no collective-action episode.
- A partial contribution explicitly linked to a commitment, preserving expected and delivered quantities separately.
- A successful outcome represented separately from unequal stakeholder distribution records.
- Overlapping interest groups with conflicting actor-level claims, preserved without automatic resolution.
- Cross-community participants drawn from two distinct existing communities, with existing affiliations unchanged.
- A commitment with no delivery, preserved as a promise only.
- A generated property test rejecting unknown commitment references.

The accepted twelve-scenario matrix now has focused test functions addressing all twelve scenarios. This does not yet mean the full acceptance suite is complete: expected-output assertions and cross-scenario consistency still need a final audit. The test matrix was updated to clarify that episode status/event consistency is deferred until a controlled vocabulary and transition policy are approved.

Ruff formatting diagnostics identified spacing and comprehension-layout differences in the added test file; these have been corrected in test/source commit 04effb2183219d9af9a74086964ab2881a0020bd. The H0 workflow configuration was restored after a temporary formatting-diagnostic step in commit dee84487e43706de80bc6de2b89271dd3964e005. CI for the corrected latest PR head is pending; the historical results in section 5 must not be attributed to these newer tests until the new runs pass.
## 7. Non-goals and isolation

- No RNG is used.
- No resource pool or resource-accounting API is introduced.
- No V1/V2 code or frozen model behaviour is changed.
- No existing V3 registry is passed into or mutated by the H0 module.
- No simulation behaviour is generated; the module validates, preserves and summarises scenario-supplied records only.
