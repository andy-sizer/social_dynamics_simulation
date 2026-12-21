# API-01 — V3 Group Registry Contract (Draft 001)

**Status:** Draft contract for the first Python vertical slice; not yet an accepted full V3 API.
**Module:** implementations/python/src/social_groups.py
**Contract scope:** explicit group and party records; no social-group inference or behavioural mechanism.

## 1. Public operations

| Operation | Inputs | Success result | Errors / side effects |
|---|---|---|---|
| GroupRegistry() | none | empty registry | no side effects outside instance |
| add_individual(individual_id) | non-empty unique ID | None | ValueError for blank/duplicate ID; no mutation |
| create_group(group_id, tick) | unique non-empty ID; non-negative tick | group record | ValueError for duplicate ID/invalid tick |
| join_group(individual_id, group_id, tick, reason) | existing individual, active group, valid tick, optional reason | membership record | ValueError for unknown ID, dissolved group, invalid time, duplicate active membership, or time regression |
| leave_group(individual_id, group_id, tick, reason) | active membership and valid tick | closed membership | ValueError if no active membership or tick precedes start |
| group_members(group_id, tick) | known group; non-negative tick | sorted tuple of member IDs | ValueError for unknown group/invalid tick |
| create_party(party_id, tick, activity) | unique ID; valid tick | party record | ValueError for duplicate ID/invalid tick |
| join_party(individual_id, party_id, tick) | known individual and active party | party membership | ValueError for unknown ID, closed party, duplicate active membership, invalid time |
| leave_party(individual_id, party_id, tick) | active party membership | closed party membership | ValueError for no active membership or invalid time |
| close_party(party_id, tick) | active party with no active participants | closed party | ValueError if unknown/closed/participants remain |
| dissolve_group(group_id, tick) | active group with no active members | dissolved group | ValueError if unknown/closed/members remain |

## 2. Data and temporal guarantees

- Individual, group and party IDs are caller-supplied non-empty strings. Membership episodes receive monotonic integer IDs in separate group-membership and party-membership namespaces. Production/global ID strategy remains open.
- Model time is a non-negative integer tick; booleans are invalid despite Python's bool/int relationship.
- Intervals are half-open [start_tick, end_tick); null end denotes active.
- Multiple concurrent affiliations to different groups are representable.
- Duplicate active affiliation to the same group is rejected.
- Party and group membership are independent.
- Member query returns a deterministic sorted tuple.
- Events are append-only and sequenced. Join/leave events carry the stable membership episode ID. Failed calls leave records, ID counters and events unchanged.
- add_individual is setup-time registration, not a simulated birth/entry event; it has no tick argument and emits no event. Demographic event semantics are deferred.\n- The registry has no RNG and no hidden stochastic behaviour; seeded reproducibility belongs to simulation orchestration.

## 3. Event contract

Each successful state transition appends one event with sequence number (strictly increasing), event type, tick, relevant entity IDs, and optional reason/activity metadata. No event is emitted for a rejected operation. The prototype does not yet define serialisation, persistence, concurrency, rollback across processes or cross-run identity.

## 4. API-01 test obligations

Each public operation requires tests for valid inputs and exact return contract; invalid/missing/unknown identifiers; boundary ticks and invalid types; expected state transition and event payload; duplicate/repeated operation; temporal regression; atomic failure (state and event log unchanged); deterministic query ordering; seeded simulation integration once an RNG-driven process exists.

Property-based tests should generate valid and invalid lifecycle sequences and assert invariants after every successful operation. Integration tests should combine group membership, party participation and temporary absence without conflating them.

## 5. Explicit exclusions

No automatic affiliation inference, network thresholds, group fission/merger, kinship, households, camp movement, reproduction, care, ecological drivers, resource pooling or inequality mechanisms. Those require separate scientific specification and acceptance.

## 6. Acceptance criteria

This draft can be accepted only after entity and lifecycle definitions are reviewed; unresolved policy choices are recorded; implementation and test behaviour match this contract; API-01 coverage is demonstrated by test output; and scientific review confirms that the data model does not force a particular social organisation.


## 7. Descriptive diagnostics API (prototype extension)

Module: implementations/python/src/social_group_diagnostics.py

| Function | Contract |
|---|---|
| group_size_series(registry, group_id, ticks) | Return tick/count pairs in caller-supplied order using authoritative membership intervals. |
| party_members_at(registry, party_id, tick) | Return sorted active party participants. |
| party_affiliation_profile(registry, party_id, tick) | Return participant affiliations, outsiders, shared-group pairs, separate-group pairs and outsider pairs. |
| membership_durations(registry, group_id, through_tick) | Return membership ID, person, membership start, observed end and duration for each episode; censor active intervals and clip closed intervals to the observation horizon. |

Diagnostics are descriptive summaries of recorded state, not inferred social affiliation or validated scientific indicators. Their category definitions and interpretation require scientific review. The synthetic fission-fusion schedule is a representational test only.


## 8. Public read-only surface and API-01 applicability

Read-only registry properties:
- events: immutable tuple of sequenced RegistryEvent records.
- groups: immutable tuple of SocialGroup records, ordered by group ID.
- group_memberships: immutable tuple of GroupMembership episodes in creation order.
- parties: immutable tuple of Party records, ordered by party ID.
- party_memberships: immutable tuple of PartyMembership episodes in creation order.

Public record types are immutable dataclasses. GroupMembership carries a registry-local membership_id; PartyMembership carries a registry-local party_membership_id. These IDs are monotonic within one registry instance and remain attached to join/leave events. They are not globally unique across simulation runs; cross-run identity is deferred to persistence/run metadata.

| API-01 obligation | Prototype treatment |
|---|---|
| Input validation | Implemented and tested for IDs, ticks, state and temporal constraints. |
| Outputs | Implemented; immutable records, deterministic tuples and diagnostic summaries. |
| State changes | Implemented for explicit group/party creation, join, leave, close and dissolution. |
| Error behaviour | ValueError contract; failed operations are tested for atomicity. |
| Resource accounting | Not applicable: this registry does not allocate, transfer, consume or store model resources. |
| Event recording | Implemented for lifecycle transitions; each event has sequence, tick and relevant entity/membership IDs. Setup-time add_individual is not a demographic event. |
| Seeded reproducibility | Not applicable to this deterministic data layer; no RNG is used. A future stochastic mechanism must define and test RNG ownership and seeded replay at its own API boundary. |

This applicability table prevents the absence of resource or stochastic mechanisms from being mistaken for missing tests. If either capability is later added, this contract and its test matrix must be revised before implementation is treated as complete.
