# V3 Conceptual Entity–Relationship Model

**Status:** Working conceptual model for review; not yet an approved scientific specification.
**Date:** 21 December 2026

## 1. Design objective

Represent social affiliation, temporary association, residence, kinship and observed interaction as distinct but related dimensions. The model must allow cohesive groups, fission-fusion communities, overlapping networks, household variation and relatively solitary lives. It must not encode a single preferred social form.

The first implementation should be event-oriented and deliberately small. It should record what the model explicitly knows and derive summaries from those records, rather than duplicating mutable counts.

## 2. Conceptual entities

| Entity | Identity and core fields | Meaning |
|---|---|---|
| Individual | individual_id; demographic state; individual.location_id | Agent/person; identity is independent of residence and affiliation. |
| SocialGroup | group_id; created_at; dissolved_at; status; optional predecessor/successor links | Persistent affiliation identity. Generic concept; “community” may be a label. |
| GroupMembership | membership_id; individual_id; group_id; start_tick; end_tick; entry/exit reason | Time-bounded affiliation. |
| Party | party_id; start_tick; end_tick; activity/context | Temporary association, potentially spanning groups. |
| PartyMembership | party_membership_id; individual_id; party_id; start_tick; end_tick | Time-bounded participation in a party. |
| Household | household_id; household.location_id; residence/resource policy | Residential and resource-management unit. |
| HouseholdMembership | individual_id; household_id; start_tick; end_tick | Time-bounded household association. |
| Camp / Settlement | camp_id; camp.location_id; spatial identity and history | Place/residential context, not a group. |
| KinshipTie | person_a; person_b; relation_type; valid interval; provenance | Explicit kin relationship, with direction where required. |
| Encounter | encounter_id; tick/interval; location_id; participants | Bounded co-presence or contact. |
| InteractionEvent | event_id; time; participants; type; direction; context | Recorded action; one event does not automatically create a persistent tie. |
| SocialTie | tie_id; endpoints; type/sign; valid interval; provenance | Explicit or derived relationship summary. Derived ties retain provenance and method. |
| GroupEvent | event_id; group_id(s); tick; event_type; participants; cause | Audit trail for joining, leaving, dissolution, fission, merger and other transitions. |

The first prototype need not implement all these entities. It should begin with individuals, social groups, group memberships, parties, party memberships and a transition/event log.

## 3. Relationship cardinalities and temporal semantics

- Individual ↔ SocialGroup: many-to-many over time through GroupMembership. Multiple concurrent affiliations remain representable; whether they are allowed in every scientific scenario is an open policy.
- Individual ↔ Party: many-to-many over time through PartyMembership. A party may contain members of different persistent groups and non-members.
- Individual ↔ Household: time-bounded membership. Household membership does not imply group membership.
- Individual ↔ Camp: location history; never infer group membership from location.
- Individual ↔ Individual: zero or more kinship ties, social ties and interaction events. These are distinct relations with distinct provenance.
- SocialGroup ↔ SocialGroup: possible predecessor/successor, alliance, conflict or merger relations; represent only when a defined event/mechanism creates them.
- Encounter ↔ Individual: many-to-many participation; an encounter does not imply affiliation.

All time-bounded records use half-open intervals [start_tick, end_tick): start is included; end is excluded; a null end means currently active. Tick is a model-time integer, not a wall-clock timestamp. Its unit (season/year/substep) must be declared by simulation configuration.

## 4. Identity and state ownership

- IDs are stable and unique within entity type; never recycle IDs.
- Individual.location_id, Household.location_id and Camp.location_id are distinct fields with distinct semantics (LOC-01).
- Membership intervals are authoritative for membership. Group size and current membership lists are derived.
- Event records are append-only within a run. Corrections should be explicit compensating events or a reproducible rebuild, not silent mutation.
- Social ties inferred from events are derived data; retain algorithm/version and source-event references.
- A group's identifier is not evidence of its continuing social reality. Continuity requires membership/organisation evidence or an explicit transition rule.

## 5. Initial implementation boundary

**Implement first:** explicit group creation, time-bounded individual affiliation, departure, party creation and party participation, dissolution when empty, and an event log.

**Defer:** automatic group inference from networks; kinship generation; household and camp resource dynamics; multi-level/nested groups; social tie weighting; automatic fission/merger; ecological, reproductive, care, cultural or conflict mechanisms.

This boundary gives us an executable vertical slice while avoiding premature assumptions about why groups form or persist.

## 6. Scientific observables

From the core records we can calculate group size and membership duration distributions; membership entry, exit and turnover; group persistence and empty/dissolved duration; party size, duration, composition and switching; time alone versus in parties; party composition relative to persistent group membership; and later, overlap with household, kinship and location.

Do not equate a stable ID with a stable group. Report both identifier continuity and observed membership/interaction continuity.

## 7. Open questions

1. What evidence or rule constitutes persistent affiliation?
2. Can an individual hold multiple concurrent group memberships in the baseline scenario?
3. What distinguishes a temporary party from an emerging daughter group?
4. When a group splits, which successor (if any) retains the original identity?
5. Can parties span groups, and how are cross-group parties interpreted?
6. How are adoption, incorporation, visitors and temporary absences represented?
7. Which social ties are explicit state and which are derived from interaction events?
8. What tick resolution is needed to represent meaningful association dynamics?

## 8. Acceptance path

Review definitions and edge cases first. Then accept a minimal data contract and lifecycle semantics. The prototype is a design probe, not a claim that these rules describe human or primate social evolution. Scientific mechanisms and thresholds require separate evidence and decisions.
