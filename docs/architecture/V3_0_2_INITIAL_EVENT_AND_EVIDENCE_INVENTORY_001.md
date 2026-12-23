# V3.0.2 Initial Event and Evidence Inventory

**Document ID:** V3-ARCH-EVENT-INVENTORY-001  
**Date:** 23 December 2026  
**Status:** Source-derived inventory for review; not an approved event catalogue or implementation specification.

## 1. Purpose and scope

This inventory examines the current V3 Python domain/evidence modules on branch `v3.0.2-scheduler-s10-s14-ci-refresh`. Its purpose is to identify what the code actually records today, without treating supplied data, derived summaries or registry operations as endogenous social behaviour.

The inventory is deliberately conservative. It distinguishes:
- explicit registry state-transition records created in response to API calls;
- scenario-supplied or externally observed evidence;
- derived summaries/assessments;
- software diagnostics and validation failures.

It does not inspect the historical V2 model as a source of V3 event types. The file `implementations/python/src/social_dynamics.py` identifies itself as Version 2.0.4 and is excluded from the V3 event inventory.

## 2. Executive finding

**No endogenous social-process event generator was identified in the reviewed V3 domain modules.** The current code contains explicit registry operations that append state-transition records, and several ledgers that store externally supplied or observed evidence. These are real records and may be useful in a user-facing history, but they do not demonstrate that the model autonomously generates group formation, relationship formation, cooperation, conflict, participation, contributions or other social behaviour.

The distinction is particularly important for H0: its `CoordinationEventInput` is a scenario-supplied record, not an event emitted by an H0 coordination mechanism.

## 3. Explicit registry state-transition records

These records are created by explicit public API calls. They are state transitions within a registry data layer, not endogenous behavioural decisions.

### 3.1 Group and party registry

Source: `implementations/python/src/social_groups.py`  
Source blob: `29868960d4fa93798ee195f1fbf3ebeebfecc8f9`

The module describes itself as a data-layer prototype recording explicit, time-bounded affiliations; it does not infer social groups or implement behavioural/scientific mechanisms.

| Current event_type value | Triggering operation | Record class | Interpretation boundary |
|---|---|---|---|
| `GROUP_CREATED` | `create_group` | state_transition | A group registry record was explicitly created; this is not an explanation of how a social group emerged. |
| `MEMBER_JOINED` | `join_group` | state_transition | An explicit membership interval was opened. |
| `MEMBER_LEFT` | `leave_group` | state_transition | An explicit membership interval was closed. |
| `GROUP_DISSOLVED` | `dissolve_group` | state_transition | The registry marked the group dissolved; this does not establish disappearance of people, relationships, practices or identity. |
| `PARTY_CREATED` | `create_party` | state_transition | A temporary party record was explicitly created. |
| `PARTY_MEMBER_JOINED` | `join_party` | state_transition | An explicit party-membership interval was opened. |
| `PARTY_MEMBER_LEFT` | `leave_party` | state_transition | An explicit party-membership interval was closed. |
| `PARTY_CLOSED` | `close_party` | state_transition | The party record was explicitly closed. |

The registry assigns a monotonically increasing sequence and stores an integer model tick. Its API rejects event ticks earlier than the last recorded registry event. `add_individual` registers an identifier but does not append a registry event. The existing event strings are implementation values, not yet approved stable catalogue IDs or versioned public schemas.

**Candidate logging treatment:** these explicit registry transitions are the clearest existing candidates for a state-transition channel. Before approval, the project must decide whether each is significant for the user's event log and define its stable catalogue identifier and schema. They must remain labelled as explicit registry operations, not endogenous group/party formation mechanisms.

### 3.2 Relationship episode ledger

Source: `implementations/python/src/social_relationship_episodes.py`  
Source blob: `fc22e09f1ad94abc339f26e0752b178036266216`

The module explicitly records relationships supplied by an external process or dataset and does not infer relationships from interaction, co-presence, kinship or group membership.

| Current event_type value | Triggering operation | Record class | Interpretation boundary |
|---|---|---|---|
| `RELATIONSHIP_STARTED` | `start_episode` | state_transition | An externally specified relationship episode was opened in the ledger. |
| `RELATIONSHIP_ENDED` | `end_episode` | state_transition | An explicitly recorded relationship episode was closed. |

Each record carries a sequence, tick, episode ID, source/target IDs, relationship type and evidence reference. Episode intervals are half-open. These events are generated by ledger operations, not by an endogenous relationship-formation or dissolution mechanism. Their provenance should identify the external assertion/evidence and the registry operation separately.

## 4. Scenario-supplied and observed evidence records

### 4.1 H0 collective-action input

Source: `implementations/python/src/collective_action_h0.py`  
Source blob: `c2bb07d2d50777ea5b9730b8656a52fbc05c79d0`

The module's docstring states that it stores and describes scenario-supplied records and does not infer interests, group formation, participation, coordination, contributions or outcomes.

| H0 record family | Record class | Important boundary |
|---|---|---|
| `actor_ids` | input entity identifiers | Not birth or arrival events. |
| `InterestGroupInput` | input/evidence | Supplied group description, not endogenous group formation. |
| `InterestMembershipInput` | input/evidence | Supplied membership interval, not an inferred joining process. |
| `InterestClaimInput` | input/evidence | Supplied claim and actor positions. |
| `EpisodeInput` | input/evidence | Supplied episode and declared status. |
| `ParticipationInput` | input/evidence | Supplied participation interval/status. |
| `CommitmentInput` | input/evidence | Supplied commitment and status. |
| `ContributionInput` | input/evidence | Supplied contribution/delivery record. |
| `CoordinationEventInput` | input/evidence | Supplied coordination-event description with tick/sequence; not an H0-generated coordination event. |
| `OutcomeInput` | input/evidence | Supplied outcome/status and evidence reference. |
| `DistributionInput` | input/evidence | Supplied stakeholder effect/distribution record. |

`H0Ledger` validates and canonicalises the scenario. It does not emit social-process events. `summarise_h0` produces an `H0Summary` of counts and explicit coverage gaps; this is a derived observation, not an occurrence in the simulated world.

### 4.2 Social interaction evidence

Source: `implementations/python/src/social_interaction_evidence.py`  
Source blob: `01cc9779f6c7753ce98e84de5c0fd906dcf5ecb3`

The module is an evidence ledger. `record_window` stores an observation window; `record_interaction` stores a typed, directed interaction observation (currently cooperation, care, conflict, avoidance or neutral association). These are supplied/observed records, not behaviours generated by a simulation mechanism. `counts` and `complete_windows_without_events` are derived summaries. A complete window without a coded event is not proof that no social tie exists.

### 4.3 Social affiliation experiment evidence

Source: `implementations/python/src/social_affiliation_experiments.py`  
Source blob: `1fe7ac9e97bf5f8390c09facee1e01324e1c799d`

`record_opportunity` and `record_association` store explicit dyadic evidence. `evidence` derives pair-level counts/rates/coverage. Policy `assess` methods return candidate dyadic assessments. These outputs are not group membership, group formation or a confirmed affiliation state. The H0 policy explicitly declines inference; the H1 recurrent-association policy is a screening candidate and not a validated social mechanism.

### 4.4 Observation-provenance ledger

Source: `implementations/python/src/social_observation_evidence.py`  
Source blob: `189b99812a1e3fe9dbb609bbfa58d996f8d32590`

`record` appends observer/method/protocol-specific reports with a sample interval, optional event-time uncertainty, effort and evidence reference. These are observation reports. `conflicts` and `replicate_summaries` derive comparisons across reports; they do not adjudicate ground truth or create social events.

## 5. Derived diagnostics and scenario fixtures

The following source modules provide descriptive or experimental outputs, not endogenous social event producers:

- `social_group_diagnostics.py`: group-size series, party membership/affiliation profiles and membership durations.
- `social_group_schedule_diagnostics.py`: party-size series, individual party presence and roster turnover.
- `social_group_scenarios.py`: deterministic synthetic group/party schedule fixtures.
- `social_affiliation_scenarios.py`: synthetic counterexamples and policy-screening fixtures.
- `scheduler_adapters.py` and `scheduler_experiment.py`: scheduler experiment infrastructure, not social-process event generation.
- `input_validation.py`: input validation; failures belong to software diagnostics, not the simulation event catalogue.

These modules may later support derived views or test evidence, but their outputs must not be presented as historical simulation occurrences.

## 6. Candidate initial inventory status

| Area | Existing records | Current classification | Endogenous social event mechanism identified? |
|---|---|---|---|
| Group/party registry | Eight explicit registry transition types | Explicit-operation state transitions | No |
| Relationship episodes | Start/end registry transitions | Explicitly supplied relationship state transitions | No |
| H0 collective action | Scenario input record families, including coordination-event inputs | Scenario-supplied evidence | No |
| Interaction evidence | Observation windows and typed dyadic observations | Observed/input evidence | No |
| Affiliation experiments | Encounter opportunities, association observations, derived policy assessments | Evidence and derived assessment | No |
| Observation provenance | Observer reports, conflicts and replicate summaries | Observed evidence and derived summaries | No |
| Group/party diagnostics | Counts, profiles and duration series | Derived observations | No |

This table is an inventory of existing code, not an approval that every record should appear in the user's significant-event log.

## 7. Proposed first catalogue scope for review

A conservative first catalogue proposal could consider:
1. explicit group/party registry state transitions;
2. explicit relationship-episode start/end transitions;
3. a separately labelled evidence channel for scenario-supplied and observed records;
4. a derived-observation channel for summaries and diagnostics;
5. a separate software-diagnostics channel.

No endogenous demographic, resource, reproductive, cooperation, competition, group-emergence, institutional or other social-process event type can be added on the basis of this source inventory. Such types require an actual model mechanism with a defined occurrence rule.

## 8. Open questions

1. Should explicit registry transitions be included in the primary chronological event view, or shown in a distinct registry/state-change view?
2. Should scenario-supplied and observed evidence be displayed alongside model events, or in a separate evidence view with cross-links?
3. Which derived summaries should be exposed in the user interface, and at what observation points?
4. Which explicit registry transitions are significant enough to be included by default, if any?
5. What stable catalogue IDs and schemas should replace or wrap the current implementation-specific event strings?

These questions remain open. No default recording mode is selected.

## 9. Governance and limitations

The inventory is based on source files identified above on the stated branch. It is not an exhaustive review of every test, benchmark, legacy module or external dataset. It makes no claim that the absence of an event producer in these modules proves no such mechanism exists elsewhere; the model-process inventory and architecture review must be used to complete coverage.

No code was changed. No event type, scientific mechanism, ontology, scheduler, storage format, UI, buffering strategy, PR merge or release is approved by this document.
