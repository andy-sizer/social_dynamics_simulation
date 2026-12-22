# V3 Collective-Action H0 Implementation Status 001

**Status:** Initial implementation in review  
**Target integration branch:** `v3.0.1`  
**Implementation branch:** `v3.0.1-collective-action-h0-implementation`  
**Pull request:** [#50 — Implement deterministic explicit-input collective-action H0](https://github.com/andy-sizer/social_dynamics_simulation/pull/50)  
**Baseline commit:** `b73fc0b1bdcf5e1f75ff106ff85188f1733de50d` (PR #49 merge)  
**Latest source/test head:** `1b3cfbb3276ee27bbe8ad0740cfe90ca3c8cac33`; source, tests and all three CI workflows verified for this exact head.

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

Latest verification is green for PR head `6dbfd776a0bede3b909a7969902840637249caad` (CI checks the synthetic PR merge candidate `49f0f5a458951dcf6a5a01080159edf0d733bb3d`):

- [V3 Collective Action H0 CI — run 50879387383](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50870151117): Ruff lint and formatting passed; **75 H0 tests passed** in 2.96 seconds; H0 line/branch coverage is **95.35%** (337 statements, 112 branches; 10 statements and 11 branch paths remain uncovered); benchmark and compilation passed.
- [Python Code Quality — run 50879387680](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50870150892): passed.
- [Repository Python CI — run 50879387439](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50870150954): **497 passed** in 46.87 seconds; compilation and coverage-artifact upload passed; selected V2.0.5 modules retained **100.00% line and branch coverage** (719 statements, 272 branches).

The full Python CI coverage command measures `benchmarks.run_baseline` explicitly rather than the entire `benchmarks` package. It preserves the V2.0.5 coverage gate while excluding the separate V3 H0 benchmark from that selected-module calculation. A coverage warning notes that `social_dynamics` was imported before measurement; do not interpret the 100% figure as whole-repository coverage.

The H0 benchmark completed at 100, 1,000 and 5,000 actors (three repetitions):

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.594 ms | 1.274 ms | 0.012 ms | 37,800 bytes |
| 1,000 | 8,200 | 5.317 ms | 11.161 ms | 0.024 ms | 382,128 bytes |
| 5,000 | 41,000 | 29.966 ms | 62.671 ms | 0.102 ms | 2,777,712 bytes |

These are deterministic data-layer engineering measurements from the GitHub Actions runner, not simulation runtime benchmarks. Validation/build times rise approximately in proportion to input size over this limited range; the 5,000-actor build takes about 54 times the 100-actor build for 50 times as many records. This is a useful scaling sanity check, not an asymptotic claim or a forecast of whole-simulation performance. No long-horizon or population-scale social simulation experiment has been executed, so no emergent behavioural patterns or empirical validity conclusions can be drawn.

The new focused tests now cover the twelve stipulated synthetic scenarios at function level, but expected-output assertions and cross-scenario consistency still require final audit. The focused registry-isolation test exercises four existing V3 registries; it is not proof of isolation from every current or future module. Passing CI does not close the remaining obligations in section 4, especially formal status/event consistency, quantitative commitment-to-delivery reconciliation, exhaustive property generation and broader integration coverage. Ruff formatting was corrected in commit `e5d36b09cd135dd752d0f02798c3cfbd97ae81aa`; the temporary diagnostic workflow step was removed in final workflow-restoration commit `6dbfd776a0bede3b909a7969902840637249caad`. No local test execution is claimed.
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

Ruff formatting diagnostics identified spacing and comprehension-layout differences in the added test file. These were corrected in commit `e5d36b09cd135dd752d0f02798c3cfbd97ae81aa`; the temporary diagnostic workflow step was removed in commit `6dbfd776a0bede3b909a7969902840637249caad`. All three CI workflows for this latest PR head have now passed; see section 5.
## 7. Non-goals and isolation

- No RNG is used.
- No resource pool or resource-accounting API is introduced.
- No V1/V2 code or frozen model behaviour is changed.
- No existing V3 registry is passed into or mutated by the H0 module.
- No simulation behaviour is generated; the module validates, preserves and summarises scenario-supplied records only.


## 8. Verification refresh — 22 December 2026

The implementation-status record was refreshed against PR head `df5df730ffd823777656bbe0f551e2f5234c37a8` after the documentation update commit. All three workflows for that exact head completed successfully: H0 CI run [50875018199](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50875018199), Python CI run [50875018126](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50875018126), and Code Quality run [50875018190](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50875018190). The H0 run reports 73 passed, 95.32% line/branch coverage, Ruff and compilation success, and a successful benchmark. Repository Python CI reports 495 passed and 100% line/branch coverage for the explicitly selected V2.0.5 modules. The refreshed benchmark medians are recorded in section 5.

The PR was initially reported as not mergeable while GitHub was recalculating its merge state. A subsequent fresh PR fetch reports `mergeable: true`. The comparison shows `v3.0.1` contains two commits not yet in this feature branch, both affecting the interest-group research-design document; `main` is an ancestor of the feature branch and has no unique commits to bring across. The feature branch has not been updated from `v3.0.1` yet. Recheck branch synchronization before final promotion. No merge has been performed.


## 9. Constructor-boundary review and final verification refresh — 22 December 2026

A final API-boundary review found that callers could instantiate the public frozen `H0Ledger` dataclass directly, bypassing the validation and canonical ordering guaranteed by `build_h0_ledger()`. The implementation now enforces validation and canonicalisation in `H0Ledger.__post_init__`; the builder delegates to that single construction path. Regression test `test_direct_ledger_construction_validates_and_canonicalises` verifies that direct construction rejects an invalid scenario and canonicalises a valid unordered one without mutating its input.

The synthetic matrix now explicitly maps each of the twelve stipulated scenarios to its focused assertion. A dedicated H0-SYN-011 test verifies that a known successful outcome does not convert an unknown distribution into a known value. The API contract now states the direct-constructor invariant. The positive-duration interval rule is also documented consistently as a provisional implementation convention, pending review before promotion.

All three workflows passed for source/test head `1b3cfbb3276ee27bbe8ad0740cfe90ca3c8cac33`:
- H0 CI [run 50879387383](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50879387383): Ruff and formatting passed; **75 tests passed**; line/branch coverage **95.35%**; benchmark and compilation passed.
- Python Code Quality [run 50879387680](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50879387680): passed.
- Repository Python CI [run 50879387439](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50879387439): **497 tests passed** in 46.87 seconds; compilation and coverage artifact upload passed; selected V2.0.5 modules retained **100% line and branch coverage**. The existing coverage warning about `social_dynamics` being imported before measurement remains; the 100% figure is not whole-repository coverage.

The latest H0 benchmark medians were:
| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.594 ms | 1.274 ms | 0.012 ms | 37,800 bytes |
| 1,000 | 8,200 | 5.317 ms | 11.161 ms | 0.024 ms | 382,128 bytes |
| 5,000 | 41,000 | 29.966 ms | 62.671 ms | 0.102 ms | 2,777,712 bytes |

These remain data-layer measurements, not long-horizon simulation benchmarks. The PR is still a draft and has not been merged. The feature branch is two commits behind `v3.0.1`; `main` is an ancestor of `v3.0.1` and contains no unique commits to bring into this feature branch. The required integration-branch sync is prepared as [PR #51](https://github.com/andy-sizer/social_dynamics_simulation/pull/51), from `v3.0.1` into `v3.0.1-collective-action-h0-implementation`; it changes only the research-design document. PR #51 is open and currently mergeable, awaiting the user's merge. PR #50 remains a draft and has not been merged. Re-run CI after PR #51 is merged and the H0 branch is up to date.


## 10. Branch synchronization completed — 22 December 2026

PR #51, [Sync v3.0.1 into H0 implementation branch](https://github.com/andy-sizer/social_dynamics_simulation/pull/51), was merged into `v3.0.1-collective-action-h0-implementation` using a merge commit. The merge commit is `32625e71fc6fe00221395d1d395684f36fef4da9`. This brings the latest `v3.0.1` research-design changes into the H0 implementation branch. The merge did not change the target branch of PR #50 and did not merge PR #50.

A fresh comparison now reports the H0 implementation branch as **101 commits ahead and zero commits behind** `v3.0.1`; the merge base is the current `v3.0.1` tip `eb78b2ccf6193ef2da5556cac7a4b7d2ac909dfd`. Thus the requested branch synchronization is complete.

PR #50 remains open and in draft. Its current head is the PR #51 merge commit above. A fresh PR fetch reports `mergeable: true`. Three checks were running on that exact head when this record was refreshed:
- Ruff: [run 50894506317](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50894506317)
- Repository Python tests: [run 50894506348](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50894506348)
- H0 contract/tests/benchmark: [run 50894506258](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50894506258)

These checks must complete successfully before PR #50 is considered ready for promotion. The remaining acceptance gaps in section 4 are unchanged; a green CI run does not close them. No merge or promotion of PR #50 is recorded here.


## 11. Current-head verification after branch sync — 22 December 2026

The documentation head `105841284413a28a37be066b6a1f800db41fa8a6` passed all three workflows:
- H0 CI [run 50894691616]: Ruff and formatting passed; **75 tests passed**; line/branch coverage **95.35%**; benchmark and compilation passed.
- Python Code Quality [run 50894691613]: passed.
- Repository Python CI [run 50894691684]: **497 tests passed** in 28.58 seconds; compilation and coverage-artifact upload passed; selected V2.0.5 modules retained **100% line and branch coverage**. The existing warning that `social_dynamics` was imported before coverage measurement remains; this is not whole-repository coverage.

Benchmark medians on that head:
| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 1.856 ms | 3.789 ms | 0.030 ms | 37,800 bytes |
| 1,000 | 8,200 | 9.451 ms | 18.438 ms | 0.037 ms | 382,128 bytes |
| 5,000 | 41,000 | 51.253 ms | 106.316 ms | 0.191 ms | 2,777,712 bytes |

These are data-layer measurements only. They do not represent whole-simulation runtime or long-horizon model behaviour.

Following the three documentation commits that recorded the sync and its governance status, the current branch comparison is **104 commits ahead and zero behind** `v3.0.1`, with merge base `eb78b2ccf6193ef2da5556cac7a4b7d2ac909dfd`. PR #50 remains open, draft and mergeable; it has not been merged. The 104-commit count includes the H0 implementation history and the three subsequent documentation commits.


## 12. V3.0.1 close-out assessment — 22 December 2026

A fresh PR fetch confirms PR #50 remains open, draft and mergeable, with head `c92edfa4046e8dae4de9062a5047cdc5a93a9e5a`. It has not been merged. The implementation branch comparison is 107 commits ahead and zero behind `v3.0.1`, with merge base `eb78b2ccf6193ef2da5556cac7a4b7d2ac909dfd`.

The exact latest head passed all three workflows:
- Ruff: run `50895297616`, passed.
- H0 contract/tests/benchmark: run `50895297534`, passed; 75 tests, 95.35% line/branch coverage, benchmark and compilation passed.
- Repository Python CI: run `50895297507`, passed; 497 tests in 32.30 seconds; compilation and coverage artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage.

### Remaining H0 acceptance work before PR #50 promotion

1. Resolve or explicitly defer episode status/event transition consistency; current labels are opaque strings because no approved vocabulary or transition policy exists.
2. Review and resolve or explicitly defer commitment-to-delivery semantics, including partial delivery and multiple deliveries. The current optional commitment link is referential only and does not reconcile quantities.
3. Complete broader property-based coverage across references, event sequences, units, missingness and invalid/atomic construction.
4. Strengthen cross-module integration tests proving read-only isolation from group/party, relationship and observation registries.
5. Explicitly approve or defer the provisional positive-duration interval and terminal-boundary event conventions.
6. Reconcile the API contract, implementation status and test matrix; mark each obligation complete or formally deferred with rationale.

These are acceptance and representation decisions, not a request to add causal mechanisms. Do not introduce endogenous group formation, leadership, hierarchy, enforcement, resource accounting, or changes to V1/V2 as part of this close-out.

### Release close-out sequence

After the above review, obtain user acceptance, move PR #50 out of draft, merge it into `v3.0.1`, rerun and verify all applicable CI on the resulting integration-branch head, check frozen V1/V2 baselines, update governance and release documentation, and create the `v3.0.1` release tag. Until then, V3.0.1 is not closed.


## 13. Scientific close-out assessment and current-head verification — 22 December 2026

A draft scientific conclusion document has been added at `docs/release/V3_0_1_SCIENTIFIC_FINDINGS_CONCLUSIONS_LIMITATIONS_001.md`. It distinguishes the scientific contribution of the deterministic explicit-input representation from empirical or causal claims. Its central conclusion is deliberately bounded: V3.0.1 establishes a tested representational baseline; it does not explain group emergence, cooperation, collective-action success or inequality dynamics, and it provides no empirical support for or against those theories.

The document is explicitly draft and requires user review. It is not evidence that the release is complete or accepted.

The current PR #50 head is `63ba8c5b3d2eeb7fa199e715fce79939cbae688d`. All three workflows on this exact head completed successfully:
- H0 CI [run 50963710590]: Ruff and formatting passed; **75 tests passed**; line/branch coverage **95.35%**; benchmark and compilation passed.
- Python Code Quality [run 50963710621]: passed.
- Repository Python CI [run 50963710601]: **497 tests passed** in 45.93 seconds; compilation and coverage-artifact upload passed; explicitly selected V2.0.5 modules retained **100% line and branch coverage** (719 statements, 272 branches). A coverage warning states that `social_dynamics` was imported before measurement; the 100% figure is not whole-repository coverage.

The latest H0 benchmark on this exact head reported:

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.971 ms | 1.940 ms | 0.009 ms | 37,800 bytes |
| 1,000 | 8,200 | 9.781 ms | 26.936 ms | 0.038 ms | 382,128 bytes |
| 5,000 | 41,000 | 49.645 ms | 99.335 ms | 0.160 ms | 2,777,712 bytes |

These are H0 data-layer engineering measurements only. They are not whole-simulation performance or long-horizon scientific results.

### 13.1 Acceptance disposition still required

The scientific conclusion draft records the following matters as open rather than silently converting implementation choices into scientific rules:
1. Episode status/event transition consistency: defer until a controlled vocabulary and transition policy are justified and approved.
2. Quantitative commitment-to-delivery reconciliation: defer until partial, multiple, disputed and late-delivery semantics are defined.
3. Positive-duration interval rule: treat as a prototype constraint only until zero-duration interval meaning is decided.
4. Terminal-boundary event convention: confirm or revise consistently across API contract, implementation and tests.
5. Broader property-based coverage and cross-module integration: decide whether the current targeted coverage is sufficient for this bounded release, and record the remaining limits.

The twelve synthetic scenarios have focused test functions, but the complete expected-output and cross-scenario consistency audit remains outstanding. Property-based coverage is targeted, not exhaustive. The existing isolation test covers four named V3 registries/evidence areas, not every module.

PR #50 remains open, draft and unmerged. The branch is 108 commits ahead and zero behind `v3.0.1` at this comparison; merge base is `eb78b2ccf6193ef2da5556cac7a4b7d2ac909dfd`. The current branch head and exact CI evidence are recorded above. The user retains authority to approve completion and create the release tag.

The release remains open until the H0 dispositions are agreed, the final test-matrix audit is complete or explicitly scoped/deferred, PR #50 is merged, final CI and frozen V1/V2 baseline checks pass on the integration branch, and governance/release documentation is complete.


## 14. Final verification after scientific close-out documentation — 22 December 2026

The latest PR #50 head at this check is `070a1b284ef488e8f85f56e4ec65bfa82f387df5`. All three workflows for this exact head have completed successfully:
- H0 CI [run 50964697594]: Ruff and formatting passed; **75 tests passed**; line/branch coverage **95.35%**; benchmark and compilation passed.
- Python Code Quality [run 50964697440]: passed.
- Repository Python CI [run 50964697439]: **497 tests passed** in 28.09 seconds; compilation and coverage artifact upload passed; explicitly selected V2.0.5 modules retained **100% line and branch coverage**. The existing warning that `social_dynamics` was imported before measurement remains; the 100% figure is not whole-repository coverage.

The H0 benchmark on this exact head reported:

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.776 ms | 1.591 ms | 0.008 ms | 37,800 bytes |
| 1,000 | 8,200 | 7.082 ms | 22.452 ms | 0.033 ms | 382,128 bytes |
| 5,000 | 41,000 | 40.146 ms | 83.378 ms | 0.128 ms | 2,777,712 bytes |

The scientific conclusion draft and both governance-register updates are present on this branch. The full scientific conclusion remains draft and requires user acceptance. No scientific hypothesis is claimed as tested or empirically validated. The outstanding H0 acceptance dispositions and twelve-scenario expected-output/cross-scenario audit in section 13 remain open. PR #50 remains open, draft and unmerged; no tag has been created.


## 15. Synthetic-scenario assertion audit and final test refresh — 22 December 2026

A code-level review of the twelve synthetic scenario mappings found two weak assertions:
- H0-SYN-005 checked only the raw fixture relationship and did not build the ledger. The test now calls `build_h0_ledger` and asserts that the stored membership actor set is `{"a1"}`, that `"a2"` participates, and that `"a2"` is not a member.
- H0-SYN-009/H0-SYN-012 checked the existence of two claims and overlapping memberships but did not assert that conflicting actor positions were preserved. The test now explicitly verifies that actor `a1` is recorded as `support` on one claim and `oppose` on the other.

The other ten scenario mappings were reviewed against their focused test functions. The scenario assertion audit is now complete for the stipulated fixtures. This is a software-representation check only; it is not empirical validation.

The exact latest test/workflow head is `ad2e5723b46ef33907f757df1db78626cd96c56c`. All three workflows passed:
- H0 CI [run 50965902003]: Ruff and formatting passed; **75 tests passed** in 4.60 seconds; line/branch coverage **95.35%**; benchmark and compilation passed.
- Python Code Quality [run 50965902022]: passed.
- Repository Python CI [run 50965902116]: **497 tests passed** in 46.34 seconds; compilation and coverage artifact upload passed; explicitly selected V2.0.5 modules retained **100% line and branch coverage**. The existing `social_dynamics` pre-import coverage warning remains; the 100% figure is not whole-repository coverage.

Latest H0 benchmark on this head:

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 1.818 ms | 3.579 ms | 0.009 ms | 37,800 bytes |
| 1,000 | 8,200 | 11.933 ms | 18.764 ms | 0.037 ms | 382,128 bytes |
| 5,000 | 41,000 | 50.342 ms | 100.799 ms | 0.161 ms | 2,777,712 bytes |

The broader property-based test families remain targeted rather than exhaustive. The focused integration test still covers four named registry/evidence areas, not every V3 module. The unresolved status/event, commitment/delivery, zero-duration interval and terminal-boundary conventions remain subject to explicit disposition. PR #50 remains open, draft and unmerged.



## 16. Bounded release acceptance assessment — 22 December 2026

The user has explicitly approved the scientific boundary for V3.0.1: this is a bounded representational release, not an explanatory model release. H0 is assessed only as a deterministic explicit-input representation. Endogenous group formation, persistence, dissolution, mobilisation, cooperation, environmental response, reproductive/caregiving mechanisms, institutional emergence and causal explanations are outside this release and are not authorised by this boundary decision.

### 16.1 Disposition of unresolved H0 semantics

The following are explicitly deferred, not silently resolved:

1. **Episode status/event consistency:** deferred beyond V3.0.1. Labels remain opaque non-empty strings; no controlled vocabulary, state machine or semantic transition inference is introduced.
2. **Commitment-to-delivery reconciliation:** deferred beyond V3.0.1. An optional commitment reference is referential only and must match actor and episode; no promised-versus-delivered arithmetic, partial allocation or multiple-delivery reconciliation is inferred.
3. **Zero-duration intervals:** the implementation rejects them under its positive-duration half-open interval convention. This is retained as a prototype/API constraint for this release only, not accepted as a universal scientific or domain rule.
4. **Episode terminal-boundary records:** the implementation permits coordination, outcome and distribution records at the episode end tick. This remains a documented representation convention, not a general claim about the temporal ontology of collective action.
5. **Property-based coverage:** targeted generated properties are present for actor-ID canonicalisation, interval validity, terminal-boundary records, half-open contribution timing, unknown actor references, duplicate same-tick event sequences, typed contribution values/units, explicit zero distribution and unknown commitment references. This is bounded evidence, not exhaustive property coverage.
6. **Cross-module isolation:** the integration test verifies no mutation of the group/party, relationship, interaction-evidence and observation-evidence registries. It does not establish universal isolation from every current or future module.

The twelve stipulated synthetic scenarios have now had a code-level assertion audit. The two weak assertions previously identified were strengthened; the other ten mappings were reviewed. This closes the stated synthetic-scenario assertion audit, not empirical validation.

### 16.2 Latest exact-head verification

PR #50 head `94d8b339f51cc3fd50e30aa801992d8a6c047c3e` was freshly checked. All three workflows completed successfully:

- H0 CI run [50966228491](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228491): Ruff and formatting passed; **75 tests passed**; line/branch coverage **95.35%**; benchmark and compilation passed.
- Python Code Quality run [50966228518](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228518): passed.
- Repository Python CI run [50966228669](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228669): **497 tests passed**; compilation and coverage artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage. The pre-import coverage warning remains; this is not whole-repository coverage.

Latest H0 benchmark (Python 3.13.18; three repetitions):

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.746 ms | 1.469 ms | 0.007 ms | 37,800 bytes |
| 1,000 | 8,200 | 7.076 ms | 15.224 ms | 0.033 ms | 382,128 bytes |
| 5,000 | 41,000 | 40.323 ms | 85.538 ms | 0.135 ms | 2,777,712 bytes |

These are H0 data-layer measurements only, not whole-simulation performance or long-horizon results.

### 16.3 Current integration and release state

- PR #50 remains open, draft and unmerged; the user retains merge authority.
- The implementation branch is **124 commits ahead and zero behind** `v3.0.1`; merge base is `eb78b2ccf6193ef2da5556cac7a4b7d2ac909dfd`.
- The scientific conclusion document is a draft and has been refreshed against this evidence.
- Final integration-branch CI and frozen V1/V2 baseline checks remain required after PR #50 is merged.
- No release tag has been created. The user retains release/tagging authority.


## 17. Verification of the refreshed documentation head — 22 December 2026

After the scientific close-out, API contract, test matrix and governance records were refreshed, the documentation head `bdd8f4d2b49d9f64776a6ffd1d1211e26c01b3eb` passed all three workflows:

- H0 CI run [50970480541](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50970480541): Ruff/format passed; **75 tests passed**; line/branch coverage **95.35%**; benchmark and compilation passed.
- Python Code Quality run [50970480635](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50970480635): passed.
- Repository Python CI run [50970480668](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50970480668): **497 tests passed** in 26.44 seconds; compilation and coverage-artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage. The known `social_dynamics` pre-import coverage warning remains; the 100% figure is not whole-repository coverage.

H0 benchmark medians on this head:

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.987 ms | 1.934 ms | 0.009 ms | 37,800 bytes |
| 1,000 | 8,200 | 9.391 ms | 19.104 ms | 0.037 ms | 382,128 bytes |
| 5,000 | 41,000 | 52.571 ms | 101.159 ms | 0.165 ms | 2,777,712 bytes |

These remain data-layer measurements, not whole-simulation performance or long-horizon scientific evidence. PR #50 remains open, draft and unmerged. The PR is mergeable after checks completed. No release tag has been created.


## Final exact-head verification — 22 December 2026

The latest PR #50 head after the close-out documentation updates is `fdfc0930f56595fe1266229143f80b6be4ff00be`. All three workflows passed:

- H0 CI run [50970777024](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50970777024): **75 tests passed**, **95.35% line/branch coverage**, lint, formatting, benchmark and compilation passed.
- Python Code Quality run [50970776897](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50970776897): passed.
- Repository Python CI run [50970776983](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50970776983): **497 tests passed** in 26.80 seconds; compilation and coverage-artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage. The known pre-import warning remains; this is not whole-repository coverage.

H0 benchmark medians on this head:

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 1.206 ms | 2.508 ms | 0.012 ms | 37,800 bytes |
| 1,000 | 8,200 | 9.589 ms | 13.868 ms | 0.032 ms | 382,128 bytes |
| 5,000 | 41,000 | 39.772 ms | 76.382 ms | 0.133 ms | 2,777,712 bytes |

The benchmark remains a data-layer engineering measurement only. PR #50 is open, draft, unmerged and mergeable. The branch is 132 commits ahead and zero behind `v3.0.1`; merge base remains `eb78b2ccf6193ef2da5556cac7a4b7d2ac909dfd`. No tag has been created. Final integration-branch verification and frozen V1/V2 baseline checks remain required after merge.


## 19. H0 implementation merged into V3.0.1 — 22 December 2026

PR #50 was merged into `v3.0.1` at `c2ee77f9e0738abad7cb8887fda41b444bea5bfd`. The merge commit has the expected two parents: the prior integration head `eb78b2ccf6193ef2da5556cac7a4b7d2ac909dfd` and the accepted H0 implementation/documentation head `6b2494567ed35a09f481ab7a5e004004039b31da`.

The PR event history records the move from draft to ready-for-review and the merge under the repository account `andy-sizer`. The PR description was refreshed to reflect the approved bounded release boundary, explicit deferrals and latest pre-merge CI evidence.

Post-merge checks on the merge commit:
- Python Code Quality / Ruff: passed (run 50971318466).
- H0 CI: passed (run 50971318475; 75 tests; 95.35% line/branch coverage; benchmark and compilation passed).
- Repository Python CI: still running at the time this note was written (run 50971318869).

PR #50 is closed and merged. This is implementation integration, not final V3.0.1 release closure. The scientific conclusion remains a draft pending user review. Final post-merge CI, frozen V1/V2 baseline verification, and release-document review remain required. No V3.0.1 tag or release has been created.


## Final post-merge verification and baseline scope — 22 December 2026

PR #50 merge commit `c2ee77f9e0738abad7cb8887fda41b444bea5bfd` passed all post-merge checks:
- H0 CI run `50971318475`: 75 tests passed; 95.35% line/branch coverage; benchmark and compilation passed.
- Python Code Quality / Ruff run `50971318466`: passed.
- Repository Python CI run `50971318869`: 497 tests passed in 48.66 seconds; compilation and coverage-artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage. The known pre-import coverage warning remains; this is not whole-repository coverage.

The PR diff contains no V1 or V2 model-source changes. The repository Python CI provides V2 regression evidence as stated above. V1 source preservation is established by the changed-file comparison; this should not be described as an independent V1 test run.

The latest integration documentation head `659d799f5abd4bcfe7d7a5c063ccc5dd72af1093` also passed H0 CI run `50971546919` (75 tests; 95.35% line/branch coverage; lint, formatting, benchmark and compilation passed).

PR #50 is merged. V3.0.1 is not yet declared closed: the scientific conclusion remains draft pending user review, and the final release-record review remains. No V3.0.1 tag or release has been created; the user retains tagging and publication authority.
