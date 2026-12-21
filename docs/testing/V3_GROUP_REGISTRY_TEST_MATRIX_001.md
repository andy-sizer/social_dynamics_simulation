# V3 Group Registry — Test Matrix 001

**Status:** Draft verification plan linked to API-01 Draft 001.
**Implementation:** implementations/python/src/social_groups.py

| ID | Layer | Scenario | Expected result / invariant |
|---|---|---|---|
| GR-UT-001 | Unit/API | Add unique individual | accepted; ID appears once |
| GR-UT-002 | Unit/API | Blank or duplicate individual ID | ValueError; state unchanged |
| GR-UT-003 | Unit/API | Create group with valid tick | ACTIVE group and one event |
| GR-UT-004 | Unit/API | Duplicate group ID / invalid tick | ValueError; no event |
| GR-UT-005 | Unit/API | Join known person to active group | open membership; MEMBER_JOINED |
| GR-UT-006 | Unit/API | Unknown person or group | ValueError; state unchanged |
| GR-UT-007 | Unit/API | Join dissolved group | ValueError; state unchanged |
| GR-UT-008 | Unit/API | Duplicate active membership | ValueError; state unchanged |
| GR-UT-009 | Unit/API | Leave active membership | end tick set; MEMBER_LEFT |
| GR-UT-010 | Unit/API | Leave without active membership | ValueError; state unchanged |
| GR-UT-011 | Unit/API | End tick before start | ValueError; state unchanged |
| GR-UT-012 | Unit/API | Rejoin after leaving | second interval; no history erased |
| GR-UT-013 | Unit/API | Query at start/end boundary | half-open interval semantics |
| GR-UT-014 | Unit/API | Group members query | sorted deterministic tuple |
| GR-UT-015 | Unit/API | Dissolve empty group | DISSOLVED; one event |
| GR-UT-016 | Unit/API | Dissolve with active members | ValueError; state unchanged |
| GR-UT-017 | Unit/API | Create and join party | party and party membership recorded |
| GR-UT-018 | Unit/API | Party contains individuals from different groups | allowed; group memberships unchanged |
| GR-UT-019 | Unit/API | Outsider joins party | allowed without group membership |
| GR-UT-020 | Unit/API | Close party with active participants | ValueError; state unchanged |
| GR-UT-021 | Unit/API | Leave party then close party | succeeds; group affiliation unchanged |
| GR-UT-022 | Unit/API | Event sequence | strictly increasing; exactly one per successful transition |
| GR-UT-023 | Unit/API | Failed operation | logical state and event log unchanged |
| GR-UT-024 | Unit/API | Attempt to mutate returned entity/membership/event record | immutable snapshot rejects mutation |
| GR-UT-025 | Unit/API | Failed group join | entities, memberships and event log unchanged |
| GR-UT-026 | Unit/API | Repeated same-tick transitions | deterministic sequence order preserved |
| GR-UT-027 | Unit/API | Membership episode creation and transition | unique membership IDs are retained in join/leave event provenance |
| GR-UT-028 | Unit/API | Rejected membership operation | membership ID counter is not consumed by a failed operation |
| GR-PB-001 | Property | Random valid join/leave/rejoin sequences | interval validity and no duplicate overlap |
| GR-PB-002 | Property | Random operation sequences incl. invalid actions | invariants always hold; failures atomic |
| GR-PB-003 | Property | Query any tick | returned members equal active intervals at tick |
| GR-PB-004 | Property | Permute insertion order | query output stable and sorted |
| GR-INT-001 | Integration | One persistent group, changing parties | party changes do not close group membership |
| GR-INT-002 | Integration | Individual spends interval alone | no forced group or party membership |
| GR-INT-003 | Integration | Visitor joins group party | party participation does not create affiliation |
| GR-INT-004 | Integration | Individual changes household/location (future adapter) | group membership unchanged unless explicit event says otherwise |
| GR-REG-001 | Regression | Repeated seeded scenario after orchestration added | identical event sequence and summaries |
| GR-SCI-001 | Scientific diagnostic | Fission-fusion synthetic schedule | persistent community coexists with changing party composition |
| GR-SCI-002 | Scientific diagnostic | Sparse/solitary synthetic schedule | long periods without group/party membership are representable |
| GR-SCI-003 | Scientific diagnostic | Membership turnover | continuity and turnover reported separately |
| GR-SCI-004 | Scientific diagnostic | Alternative affiliation thresholds (future) | conclusions reported with threshold sensitivity |
| GR-PERF-001 | Performance | Registry operations at increasing N memberships/events | time/memory scaling measured; no premature target |
| GR-API-001 | API-01 gate | Every exported public symbol has documented signature and contract tests | no uncontracted public API |
| GR-SCI-005 | Scientific diagnostic | Persistent group with changing party composition | group size series remains stable while party membership changes |
| GR-SCI-006 | Scientific diagnostic | Mixed party with two group affiliations and one outsider | profile distinguishes shared-group, separate-group and outsider pairs |
| GR-SCI-007 | Scientific diagnostic | Active membership at observation horizon | duration is right-censored at the observation tick |
| GR-SCI-008 | Scientific diagnostic | Membership ends after observation horizon | duration is clipped to the observation horizon |
| GR-SCI-009 | Scientific diagnostic | Individual with no group affiliation | solitary/outsider state remains representable without forced membership |

## Test execution policy

- Unit and API tests run on every change to the module.
- Property tests use bounded examples in CI and a larger scheduled profile for deeper exploration.
- Integration tests use deterministic synthetic schedules.
- Scientific diagnostics test representational capability and expose emergent behaviour for review; they are not pass/fail claims about nature.
- Performance tests report measurements and scaling; they do not gate scientific validity.
- Record Python version, dependency versions, commit SHA and test command with results.


## Current executable coverage

The current Phase 1 Python slices contain 55 tests: 16 registry tests, 6 synthetic-diagnostics tests, 21 affiliation-experiment tests, and 12 synthetic counterexample tests. The V3 registry CI validates the registry/diagnostics slice, compiles its source/tests and runs the deterministic example. The dedicated affiliation CI validates the affiliation module, enforces 100% line and branch coverage, and compiles its source/tests. The isolated focused affiliation run independently confirmed 21 passing tests and 100% line/branch coverage. Repository Python CI also runs the existing V2 regression suite. These are engineering verification gates, not scientific validation.


## API-01 applicability

Resource accounting and seeded RNG reproducibility are explicitly marked not applicable to this deterministic registry because it has no resource transactions and no stochastic operations. If those capabilities are introduced, API-01 contracts and tests must be extended before the new interfaces are accepted.


## Affiliation experiment harness — additional tests

Implementation: implementations/python/src/social_affiliation_experiments.py

| ID | Layer | Scenario | Expected result / invariant |
|---|---|---|---|
| AFF-UT-001 | Unit/API | Record opportunity for valid dyad | canonical dyad and tick retained |
| AFF-UT-002 | Unit/API | Reverse order of dyad IDs | same canonical pair |
| AFF-UT-003 | Unit/API | Blank IDs or self-pair | ValueError; no event appended |
| AFF-UT-004 | Unit/API | Negative, boolean or non-integer tick | ValueError |
| AFF-UT-005 | Unit/API | Positive association at matching opportunity | observation recorded |
| AFF-UT-006 | Unit/API | Negative association at matching opportunity | explicit non-association retained |
| AFF-UT-007 | Unit/API | Association without same-pair/same-tick opportunity | ValueError |
| AFF-UT-008 | Unit/API | Non-boolean association value | ValueError |
| AFF-UT-009 | Unit/API | Evidence summary | association rate uses observed opportunities only; coverage reports observation_count / opportunity_count |
| AFF-UT-010 | Policy | H0 explicit-membership baseline | never infers affiliation |
| AFF-UT-011 | Policy | H1 recurrent association below opportunity minimum | ineligible; score zero |
| AFF-UT-012 | Policy | H1 threshold met | candidate dyadic evidence only |
| AFF-UT-013 | Policy | Invalid H1 configuration | ValueError |
| AFF-UT-014 | Comparison | Multiple replaceable policies | stable policy and pair ordering |
| AFF-SCI-001 | Scientific diagnostic | High rate but insufficient observation opportunities | does not pass minimum-evidence screen |
| AFF-SCI-002 | Scientific diagnostic | Repeated association with adequate opportunities | candidate score reported without creating group membership |
| AFF-SCI-003 | Scientific diagnostic | Explicit negative observations | denominator includes observed non-association |

The focused V3 Affiliation Experiment CI runs the module tests, enforces 100% line/branch coverage for this module, and compiles the source/tests. These tests validate software behaviour only. H1 is a screening hypothesis, not an accepted affiliation mechanism or empirically validated measure.

 
| AFF-UT-015 | Unit/API | Duplicate opportunity for same dyad/tick | ValueError; ledger unchanged |
| AFF-UT-016 | Unit/API | Duplicate association observation for one opportunity | ValueError; ledger unchanged |
| AFF-UT-017 | Unit/API | Invalid threshold type | ValueError rather than leaked TypeError |

 
| AFF-UT-018 | Unit/API | Missing opportunities in a dyad | excluded from association-rate denominator; included in opportunity_count |
| AFF-UT-019 | Unit/API | Mixed observed positive/negative and missing opportunities | rate uses only explicit observations; coverage exposes missingness |
| AFF-UT-020 | Unit/API | Zero observed opportunities | association_rate is None; observation_coverage is 0.0 |
| AFF-UT-021 | Policy | Many opportunities but fewer than minimum observed opportunities | H1 remains ineligible; missingness cannot satisfy evidence minimum |
| AFF-UT-022 | Policy | Zero observations | no candidate; rationale identifies missing evidence, not negative association |

## Synthetic affiliation counterexamples

Implementation: implementations/python/src/social_affiliation_scenarios.py

| ID | Layer | Scenario | Expected diagnostic |
|---|---|---|---|
| AFF-SYN-001 | Scientific diagnostic | Frequent incidental association without cooperation | H1 may flag a false positive |
| AFF-SYN-002 | Scientific diagnostic | Rare encounters with reciprocal cooperation | H1 may miss a meaningful tie due to minimum opportunity rule |
| AFF-SYN-003 | Scientific diagnostic | Kinship without persistent affiliation | Kinship alone must not be treated as sufficient |
| AFF-SYN-004 | Scientific diagnostic | Strong non-kin relationship | Kinship is not necessary for a meaningful tie |
| AFF-SYN-005 | Scientific diagnostic | Persistent community tie with party switching | Party co-participation is not equivalent to community affiliation |
| AFF-SYN-006 | Scientific diagnostic | Sparse network with one meaningful tie | Cohesive group structure is not required to represent a tie |
| AFF-SYN-007 | Unit/API | Scenario catalog and stable identifiers | Six unique deterministic scenarios |
| AFF-SYN-008 | Unit/API | Default policy runner | One stable result per scenario |
| AFF-SYN-009 | Unit/API | Custom threshold policy | Screening result changes without changing stipulated scenario facts |
| AFF-SYN-010 | Unit/API | Frozen scenario records | Mutation rejected |

These scenarios use stipulated labels only. They test the failure modes of the association-only screen; they are not empirical validation.

| AFF-SYN-011 | API-03 gate | Scenario records, catalogue and runner match documented API-03 contract | signatures, immutability, deterministic order and no registry mutation verified |



## Multi-individual schedule prototype — API-04

Implementation: `implementations/python/src/social_group_scenarios.py` and `social_group_schedule_diagnostics.py`.

| ID | Layer | Scenario | Expected result / invariant |
|---|---|---|---|
| GR-SYN-001 | Unit/API | Stable scenario catalogue | Five IDs in deterministic order |
| GR-SYN-002 | Unit/API | Invalid/unknown scenario ID | ValueError; no registry returned |
| GR-SYN-003 | Integration | Persistent community with changing parties | Group membership remains stable across party roster changes |
| GR-SYN-004 | Integration | Sparse party participation | People can remain outside recorded parties while retaining group membership |
| GR-SYN-005 | Integration | Cross-group party with outsider | Party composition does not alter group memberships |
| GR-SYN-006 | Integration | Persistent affiliation with rare party overlap | Low party overlap does not close group membership |
| GR-SYN-007 | Integration | Repeated party without group membership | Repeated co-participation does not create a social group |
| GR-SYN-008 | Unit/API | Party size series | Correct half-open interval counts at sampled ticks |
| GR-SYN-009 | Unit/API | Party roster turnover | Jaccard similarity correctly distinguishes identical, partial, disjoint and empty rosters |
| GR-SYN-010 | Unit/API | Individual party presence | Explicit true/false sampled presence; no claim of isolation |
| GR-SYN-011 | Unit/API | Invalid/descending ticks and duplicate IDs | ValueError; diagnostics remain pure |
| GR-SYN-012 | API-01 | Public fixture/diagnostic interfaces | Contract, validation, deterministic output and no-mutation guarantees covered |


## API-07 observation measurement evidence

Implementation: `implementations/python/src/social_observation_evidence.py`.

| ID | Layer | Scenario | Expected result / invariant |
|---|---|---|---|
| OBS-UT-001 | Unit/API | Valid dyadic report | canonical pair, provenance and immutable record retained |
| OBS-UT-002 | Unit/API | Blank IDs/construct/observer/method/protocol/source or self-pair | ValueError; ledger unchanged |
| OBS-UT-003 | Unit/API | Unknown status code | ValueError; ledger unchanged |
| OBS-UT-004 | Unit/API | Invalid/empty sampling interval or invalid tick type | ValueError; ledger unchanged |
| OBS-UT-005 | Unit/API | Missing/reversed/out-of-window event-time bound | ValueError; ledger unchanged |
| OBS-UT-006 | Unit/API | Valid exact or uncertain event time | both inclusive bounds retained within half-open sample window |
| OBS-UT-007 | Unit/API | Effort value without unit or unit without value | ValueError |
| OBS-UT-008 | Unit/API | Non-finite, non-positive or boolean effort | ValueError |
| OBS-UT-009 | Unit/API | Duplicate observer/comparison key | ValueError; state unchanged |
| OBS-UT-010 | Unit/API | Independent observer reports | both retained as separate immutable reports |
| OBS-UT-011 | Measurement | Present/absent/unknown reports for same key | conflict preserves present and absent observer sets; unknown excluded |
| OBS-UT-012 | Measurement | Different method/protocol/window | reports not silently compared |
| OBS-UT-013 | Measurement | Replicated reports by distinct observers | pairwise agreement/disagreement counts; no reliability score |
| OBS-UT-014 | Measurement | Repeated report by same observer | not counted as independent comparison |
| OBS-UT-015 | Measurement | Missing report vs explicit absent report | missing is not converted to absence |
| OBS-UT-016 | API-01 | Failed write and immutable snapshots | state unchanged and records immutable |
| OBS-PB-001 | Property | Random status/provenance combinations | unknown never contributes to present/absent conflict |
| OBS-PB-002 | Property | Random report ordering | deterministic conflict and replicate summaries |
| OBS-INT-001 | Integration | Interaction and observation ledgers | no automatic conversion or inferred relationship |
| OBS-INT-002 | Integration | Observation uncertainty and relationship episodes | uncertainty metadata does not silently narrow/close an episode |
| OBS-SCI-001 | Scientific diagnostic | Unequal effort across samples | effort remains visible; no unvalidated normalisation |
| OBS-SCI-002 | Scientific diagnostic | Observer disagreement | disagreement is surfaced, not resolved by majority vote |
| OBS-SCI-003 | Scientific diagnostic | Different methods/protocols | comparisons remain stratified |
| OBS-SCI-004 | Scientific diagnostic | Uncertain event timing | interval retained without invented probability distribution |

The executable unit/API tests exercise the validation and summary paths. Property-based and cross-module integration rows are planned gates, not claimed as implemented. Focused CI enforces full line/branch coverage for the current module. These tests establish software behaviour, not empirical observer validity.
