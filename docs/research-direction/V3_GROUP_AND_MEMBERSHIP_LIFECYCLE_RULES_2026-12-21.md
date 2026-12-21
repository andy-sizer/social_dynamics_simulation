# V3 Group and Membership Lifecycle Rules

**Status:** Provisional operational rules for the first executable prototype; scientific thresholds and fission/merger semantics remain unresolved.
**Date:** 21 December 2026

## 1. Time convention

Use integer model ticks. Every interval is half-open [start_tick, end_tick): start is included; end is excluded. start_tick must be non-negative; a finite end_tick must be strictly greater than its start. A null end means active. Events at a tick are applied in a deterministic order defined by the calling process; the registry itself does not invent ordering between unrelated events.

## 2. Social-group lifecycle

Provisional states:
- ACTIVE: group identity exists and may accept memberships.
- DISSOLVED: group identity is closed to new membership; retained for history.

Transitions:
1. Create: allocate a new stable ID; state becomes ACTIVE; record GROUP_CREATED.
2. Add member: create a new membership interval beginning at the current tick; record MEMBER_JOINED.
3. Remove member: close the active membership interval at the current tick; record MEMBER_LEFT.
4. Dissolve: permitted only after all active memberships have ended; set dissolved tick and record GROUP_DISSOLVED.
5. No automatic transition from a change in location, household, party composition, kinship or a single interaction.

A group may be temporarily empty without automatically dissolving. Whether empty duration should trigger dissolution is a later model rule, not a data-layer invariant.

## 3. Membership lifecycle

- A membership links exactly one individual and one group.
- A person may have multiple concurrent group memberships in the data model. Scenario-level restrictions, if any, belong in validated configuration/policy, not in the entity schema.
- The same person cannot have two overlapping active membership intervals in the same group.
- Leaving closes the existing interval; it does not delete it.
- Rejoining creates a new interval, preserving the gap.
- Temporary absence from a camp or party does not close group membership.
- A party membership does not imply group membership.
- A visitor/outsider can join a party without joining its persistent group.
- Membership start/end reasons are recorded as categorical labels or structured event causes; free text alone should not be the only provenance.

## 4. Party lifecycle

Provisional states:
- ACTIVE: temporary association is open to participants.
- CLOSED: no longer accepts participants; history remains.

Create and close parties independently of group membership. Party membership may include people from several groups or no group. A person may be in more than one party only if a scenario explicitly permits overlapping activities; the prototype data structure can represent it, while policy validation remains configurable.

Closing a party requires all active party memberships to be ended. Party closure does not alter persistent group membership.

## 5. Fission and merger

Do not infer fission or merger automatically in the first prototype.

A future explicit fission event must define:
- parent group;
- one or more successor groups;
- tick and triggering rule/evidence;
- which memberships transfer and from when;
- treatment of the parent identity (closed, retained as one successor, or continuing umbrella);
- treatment of ties, shared resources, obligations and external relations.

A future merger event must define:
- predecessor groups;
- successor group;
- membership transfer tick;
- whether predecessor identities are closed or continue as affiliated units;
- treatment of ties, resources and history.

Do not silently duplicate memberships across parent and child groups. If hierarchical or overlapping identity is required, model it explicitly as a separate relationship.

## 6. Death, migration and other individual events

Death, migration, dispersal, adoption and household change are not implemented by the initial registry. Later integration must define their effects explicitly:
- death normally closes active memberships at the death tick;
- migration changes location, not necessarily group affiliation;
- dispersal may or may not end affiliation;
- adoption may create kinship/social ties and may change household membership, but not automatically group membership;
- household transfer does not automatically alter social group membership.

These are candidate rules, not accepted demographic mechanisms.

## 7. Event ordering and atomicity

- Validate all identifiers, states and times before mutation.
- A failed operation must leave all registry state and event history unchanged.
- A successful lifecycle operation updates authoritative records and appends exactly one corresponding event as one logical transaction.
- Events are ordered by monotonically increasing sequence number within a run; tick values may tie.
- Reproducible simulation orchestration must define deterministic ordering when several events occur at the same tick.

## 8. Prototype invariants

1. IDs are unique and never reused.
2. Membership and party intervals have valid bounds.
3. No duplicate overlapping membership for the same individual/group pair.
4. No new group membership in a dissolved group.
5. Dissolved groups have no active members.
6. Closed parties have no active participants.
7. Party membership does not create group membership.
8. Leaving a group does not erase history.
9. Invalid operations are side-effect free.
10. Derived group size equals the count of active membership intervals at the queried tick.\n11. Registry event ticks are globally non-decreasing; sequence numbers strictly increase, and same-tick events retain deterministic call order.\n12. Public entity, membership and event records are immutable snapshots; state transitions replace stored records rather than exposing mutable internal state.

## 9. Scientific review questions

The data layer enforces record consistency, not social truth. A valid membership record may still be a poor representation of real affiliation if the model's joining/leaving mechanisms are unrealistic. Review should ask whether the model distinguishes temporary association from durable affiliation; allows ties across absences and party changes; permits low-affiliation/solitary patterns; makes transitions explicit and inspectable; and measures group stability and turnover rather than assuming them.

These rules are provisional until reviewed and accepted.
