# V3 H0 Explicit-Input Collective-Action — Test Matrix 001

**Status:** Accepted verification baseline through PR #49; implementation and verification are in progress under PR #50  
**Related design:** `V3_EXPLICIT_INPUT_COLLECTIVE_ACTION_BASELINE_H0_DESIGN_001.md`  
**Related contract:** `V3_COLLECTIVE_ACTION_H0_API_CONTRACT_001.md`

## 1. Verification scope

The matrix tests whether the proposed H0 data layer validates, preserves and describes explicitly supplied records. It does not test or validate causal mechanisms. Fixtures are stipulated data, not empirical observations.

## 2. Unit and API contract tests

| Test ID | Area | Case | Expected result |
|---|---|---|---|
| H0-UT-001 | IDs | Empty/whitespace actor, group, episode or record ID | Reject with field-specific error |
| H0-UT-002 | IDs | Duplicate ID within one record namespace | Reject; no partial ledger |
| H0-UT-003 | References | Membership references unknown actor/group | Reject |
| H0-UT-004 | References | Episode references unknown interest group | Reject |
| H0-UT-005 | References | Ad hoc episode has no group reference | Accept |
| H0-UT-006 | Membership | Valid half-open membership interval | Accept; active at start, inactive at end |
| H0-UT-007 | Membership | End before start | Reject |
| H0-UT-008 | Membership | Zero-duration interval | Rejected by the prototype's provisional positive-duration interval rule; confirm before promotion |
| H0-UT-009 | Participation | Non-member participates in an episode | Accept |
| H0-UT-010 | Participation | Member has no participation record | Accept |
| H0-UT-011 | Participation | Membership is present but no participation input exists | Do not infer participation |
| H0-UT-012 | Episode | Group exists with no episodes | Accept |
| H0-UT-013 | Episode | Episode terminates before execution | Preserve as valid failed/withdrawn attempt |
| H0-UT-014 | Episode | Missing intermediate event | Do not infer that stage occurred |
| H0-UT-015 | Episode | Declared status conflicts with event history | Deferred until a controlled status vocabulary and transition policy are approved; currently preserve opaque labels without semantic consistency inference |
| H0-UT-016 | Event order | Same-tick events have explicit unique sequence | Accept in supplied sequence |
| H0-UT-017 | Event order | Same-tick events lack required sequence or have duplicate sequence | Reject |
| H0-UT-018 | Time | Boolean, negative, non-integer tick | Reject |
| H0-UT-019 | Commitment | Commitment exists but no delivery record | Preserve promise only; do not infer delivery |
| H0-UT-020 | Contribution | Partial delivery | Preserve expected and actual values separately |
| H0-UT-021 | Contribution | Incompatible units | Reject aggregation; preserve separate typed values |
| H0-UT-022 | Contribution | Unknown delivery | Preserve as unknown, not zero |
| H0-UT-023 | Distribution | Missing actor/stakeholder distribution | Preserve missingness; do not infer equality |
| H0-UT-024 | Distribution | Explicit zero effect | Preserve as zero, distinct from unknown |
| H0-UT-025 | Determinism | Same scenario validated/replayed repeatedly | Identical deterministic outputs |
| H0-UT-026 | Immutability | Caller mutates source containers after ledger creation | Ledger remains unchanged |
| H0-UT-027 | Immutability | Caller attempts to mutate exposed records/collections | Mutation rejected or impossible |
| H0-UT-028 | Atomicity | Invalid record occurs late in input | No partial ledger returned |
| H0-UT-029 | Isolation | H0 construction and summary | Existing group/party/relationship/observation registries unchanged |
| H0-UT-030 | Summary | Output collection ordering | Stable documented ordering |
| H0-UT-031 | Ledger constructor | Direct construction with invalid or unordered scenario | Reject invalid input; validate and canonicalise valid input |

## 3. Synthetic representational scenarios

| Test ID | Scenario | Required diagnostic |
|---|---|---|
| H0-SYN-001 | Persistent interest group, no collective action | Group exists; zero episodes; no synthetic episode generated |
| H0-SYN-002 | Ad hoc action without interest group | Episode accepted with no group membership or group link |
| H0-SYN-003 | Cross-community participants | Participants retain their pre-existing SocialGroup affiliations |
| H0-SYN-004 | Member abstains | Membership remains; no participation is inferred |
| H0-SYN-005 | Non-member participates | Participation is represented without forced membership |
| H0-SYN-006 | Mobilisation fails early | Failed episode retained; no execution/contribution inferred |
| H0-SYN-007 | Commitment not delivered | Promise and non-delivery are distinct; motive remains unspecified |
| H0-SYN-008 | Partial contribution | Expected and delivered quantities/status remain distinct |
| H0-SYN-009 | Heterogeneous interests | Conflicting actor-level claims/positions can coexist |
| H0-SYN-010 | Successful action, unequal distribution | Outcome success and distributional differences are separate |
| H0-SYN-011 | Outcome known, distribution unknown | Outcome retained; distribution coverage marked unknown |
| H0-SYN-012 | Overlapping groups and conflicting claims | Multiple memberships/claims preserved without automatic resolution |

### 3.1 Synthetic fixture execution status

PR #50 now contains focused tests for the following stipulated scenarios:
- H0-SYN-001: persistent interest group without an action episode.
- H0-SYN-002: ad hoc episode without a group link.
- H0-SYN-003: participants drawn from two distinct existing communities; existing affiliations remain unchanged.
- H0-SYN-004 and H0-SYN-005: membership and participation remain independent, including abstention and non-member participation.
- H0-SYN-006: early failed episode without inferred execution or contribution.
- H0-SYN-008: partial contribution remains distinct from the linked commitment's expected quantity.
- H0-SYN-009 and H0-SYN-012: multiple claims and overlapping groups are retained without automatic conflict resolution.
- H0-SYN-007: a commitment with no delivery is preserved as a promise only, with no contribution inferred.
- H0-SYN-010 and H0-SYN-011: outcome status and distribution records remain separate; unequal and unknown distribution can be represented.

Focused tests exercise all twelve stipulated scenarios. A code-level expected-output and cross-scenario consistency review was completed on 22 December 2026. It identified two weak assertions, both strengthened: H0-SYN-005 now builds and validates the ledger before asserting that a non-member participant remains distinct from the membership set; H0-SYN-009/H0-SYN-012 now assert that opposing actor positions on overlapping-group claims are preserved explicitly. The full twelve-scenario mapping is therefore present and its key representational assertions have been reviewed. This remains a synthetic software acceptance check, not empirical validation. The strengthened test file passed H0 CI on head `ad2e5723b46ef33907f757df1db78626cd96c56c` (75 tests; 95.35% line/branch coverage).

## 4. Property-based tests

Proposed property-based families:
- generated unique/duplicate identifiers and unresolved references;
- generated valid and invalid half-open intervals;
- generated event sequences with same-tick ordering and temporal regressions;
- generated mixtures of membership and participation to prove independence;
- generated typed contribution values to ensure incompatible units are not aggregated;
- generated missing/zero/positive/negative distribution statuses to preserve semantic distinctions;
- generated invalid late records to test atomic construction;
- generated permutations of unordered input collections to verify canonical deterministic output where input order is not semantically meaningful.

Property-based tests must use bounded, reproducible strategies and retain failing examples/seeds. They supplement, not replace, the fixed synthetic scenarios.

## 5. Integration and regression tests

- H0 can reference known Individual IDs without changing the group/party registry.
- H0 construction does not add or close SocialGroup/Party memberships.
- H0 does not write to relationship, interaction or observation ledgers.
- H0 does not mutate V2 model state or import V2 as a substitute resource API.
- Existing V3 registry, affiliation, interaction, relationship and observation test suites remain green.
- Repeated H0 fixture runs produce identical records and summaries.

## 6. Scientific interpretation safeguards

- No test may treat a stipulated fixture as empirical validation.
- No test may infer motivation from non-participation or non-delivery.
- No test may infer trust, norms, leadership, authority or enforcement.
- No test may treat absent records as negative observations unless the fixture explicitly defines complete coverage.
- No summary may convert heterogeneous contribution units into one total without a reviewed conversion model.
- No success measure may substitute for distributional analysis.

## 7. Coverage and completion policy

### 7.1 Additional H0 implementation tests added during PR #50

- Explicit contribution-to-commitment reference resolves and matches actor and episode.
- Unknown commitment references and cross-actor/cross-episode links are rejected.
- Generated episode-end boundary cases accept coordination, outcome and distribution records at the terminal tick.
- Generated half-open contribution cases reject a contribution at the episode end tick.
- Existing cross-module snapshot test verifies no mutation of group/party, relationship, interaction-evidence or observation-evidence registries.

These additions strengthen the implemented slice; they do not close every reference-family, property-based, integration or twelve-fixture obligation above.

The eventual focused H0 module should meet the project's applicable line and branch coverage policy. Coverage is necessary engineering evidence, not proof of conceptual completeness or scientific validity. API-01 contract, property-based, integration, regression and deterministic/reproducibility layers are separate obligations.

No test is marked passed by this matrix. Execution evidence must identify the exact source/test commit and completed CI run.


### 7.2 Latest execution evidence (22 December 2026)

The focused H0 workflow for PR #50 head `df5df730ffd823777656bbe0f551e2f5234c37a8` passed all 73 tests, Ruff lint/format checks, compilation and the non-gating scale benchmark (workflow run [50875018199](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50875018199)). H0 line/branch coverage was 95.32%. This confirms execution of the current focused suite, not closure of every matrix row or the remaining expected-output/cross-scenario audit. Repository Python CI also passed 495 tests on the same head (run [50875018126](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50875018126)); its 100% coverage gate applies only to the explicitly selected V2.0.5 modules.


### 7.3 Provisional interval convention clarification

The implementation uses one shared positive-duration interval validator for memberships, claims, episodes and participation. Zero-duration intervals are rejected. The API contract and this matrix now state that implementation convention explicitly while keeping it provisional for review; it is not treated as an approved substantive model rule.


Direct construction of `H0Ledger` is included in the public API boundary: invalid scenarios must be rejected and valid scenarios must be detached and canonicalised. The regression test `test_direct_ledger_construction_validates_and_canonicalises` covers both behaviours.


### 7.4 Explicit synthetic-scenario assertion mapping

| Scenario | Focused test assertion |
|---|---|
| H0-SYN-001 | `test_synthetic_persistent_interest_group_can_exist_without_action` |
| H0-SYN-002 | `test_valid_scenario_and_ad_hoc_episode_are_accepted` |
| H0-SYN-003 | `test_synthetic_cross_community_participants_keep_existing_affiliations` |
| H0-SYN-004 | `test_member_without_participation_is_not_inferred_as_participant` |
| H0-SYN-005 | `test_non_member_can_participate_and_membership_does_not_imply_participation` |
| H0-SYN-006 | `test_failed_early_episode_can_exist_without_events_or_contributions` |
| H0-SYN-007 | `test_synthetic_commitment_without_delivery_preserves_promise_only` |
| H0-SYN-008 | `test_synthetic_partial_delivery_preserves_promise_and_actual_separately` |
| H0-SYN-009 / H0-SYN-012 | `test_synthetic_overlapping_groups_and_conflicting_claims_are_preserved` |
| H0-SYN-010 | `test_synthetic_success_and_unequal_distribution_are_separate_records` |
| H0-SYN-011 | `test_synthetic_known_outcome_with_unknown_distribution_stays_unknown` |

This mapping identifies focused function-level assertions; it does not replace review of the complete expected outputs, property families or integration obligations.


## 8. Scenario assertion audit — 22 December 2026

The twelve scenario-to-test mappings were checked against the actual test functions. The H0-SYN-005 test originally asserted only the raw fixture relationship and did not build the ledger; it now calls `build_h0_ledger` and checks the stored membership and participation actor sets. The combined H0-SYN-009/H0-SYN-012 test originally checked the presence of two claims and group IDs but did not assert the opposing actor positions; it now verifies that the same actor's `support` and `oppose` positions are both retained under separate claims. The other ten scenario mappings were reviewed and their focused assertions were found to match their stated representational purpose.

This closes the code-level scenario assertion audit for the stipulated fixtures. It does not turn those fixtures into empirical evidence, and it does not close the separate broader property-based or cross-module integration limitations recorded in the implementation-status document.

The strengthened tests passed on PR #50 head `ad2e5723b46ef33907f757df1db78626cd96c56c`: H0 CI run `50965902003`, 75 passed, 95.35% line/branch coverage; Python Code Quality run `50965902022`; repository Python CI run `50965902116`, 497 passed.



## 9. Bounded verification assessment — 22 December 2026

The user-approved V3.0.1 boundary is a deterministic explicit-input representational baseline. It does not require exhaustive property-space enumeration or universal proof of cross-module isolation, but the remaining limitations must be stated and must not be described as completed coverage.

Targeted Hypothesis properties in the current implementation cover:
- canonical ordering under actor-ID input permutations;
- valid positive-duration membership intervals;
- episode-end terminal-boundary outcomes/events;
- half-open contribution timing;
- rejection of unknown actor references;
- rejection of duplicate same-tick event sequences;
- preservation of typed contribution values and units;
- distinction between explicit zero distribution and missing/unknown distribution;
- rejection of unknown commitment references.

The twelve stipulated synthetic scenario mappings have been reviewed against their focused assertions. H0-SYN-005 now validates the built ledger and verifies non-member participation; H0-SYN-009/H0-SYN-012 verify conflicting positions are both preserved. The other ten mappings were reviewed. The scenario assertion audit is complete.

The focused integration test checks read-only isolation against four named registry/evidence areas: group/party, relationship, interaction evidence and observation evidence. It is not a universal integration proof.

On PR #50 head `94d8b339f51cc3fd50e30aa801992d8a6c047c3e`, H0 CI run [50966228491](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228491) passed **75 tests** with **95.35% line/branch coverage**, lint, formatting, benchmark and compilation. Python Code Quality run [50966228518](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228518) passed. Repository Python CI run [50966228669](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228669) passed **497 tests**; its 100% coverage gate applies only to explicitly selected V2.0.5 modules, not the whole repository.

These results are sufficient evidence for the bounded representation claims in the scientific conclusion, subject to final user review. They do not establish empirical validity, causal mechanisms, exhaustive property coverage or universal integration isolation.
