# V3 Phase 1 — Social Group Foundations Workplan

**Date:** 21 December 2026  
**Status:** Working plan for the next development stage; not a frozen implementation specification.  
**Branch:** `v3/phase-1-social-group-foundation`  
**Baseline:** V2.0.7 released; V2.0.6 scientific baseline remains protected.

## 1. Why this is the next stage

V2.0.7 completed the documentation-governance and Library-to-Git migration stage. The next stage is V3 design and staged implementation. The central research priority is to understand how social groups form, persist, change, divide, merge and break down, and how these dynamics relate to kinship, households, cooperation, resources and inequality.

The model should not assume that households are the fundamental social unit, nor assume that all individuals belong to cohesive groups. It should allow a range of social arrangements and permit group structure to emerge and change through explicit processes.

## 2. Conceptual principles carried forward

1. **Persistent affiliation defines a social group more usefully than proximity alone.** Shared location, co-residence, kinship or a single cooperative encounter is not by itself sufficient evidence of group membership.
2. **Community and party are distinct.** A persistent community may remain intact while its members form, leave and re-form temporary parties or subgroups.
3. **Group membership, kinship, residence and interaction are separate dimensions.** They may overlap, but the data model must not collapse them into one relationship.
4. **Households are not assumed to be the primary social group.** A household is a residential/resource-management unit; a wider social group may contain multiple households or individuals not sharing a household.
5. **Low-affiliation and relatively solitary patterns must remain representable.** The architecture must not force every individual into a cohesive group.
6. **Organisation, structure, mating/reproductive systems and care systems are analytically distinct.**
7. **Stability is an outcome to measure, not a condition to impose.** Growth, persistence, turnover, fission, merger, dissolution, collapse and extinction must remain possible outcomes.

These are conceptual design principles from the project discussions; they do not yet fix detailed schemas, algorithms, parameter values or transition ordering.

## 3. Proposed first-stage architecture

Develop and review a minimal conceptual model containing:

- **Individual:** demographic state, attributes and current individual location.
- **SocialGroup / Community:** persistent social-affiliation identity and history.
- **GroupMembership:** time-bounded affiliation between an individual and a group.
- **Party / Subgroup:** temporary association within or across persistent groups.
- **PartyMembership:** time-bounded participation in a party.
- **Household:** residential and resource-management unit.
- **Kinship relationship:** explicit links between individuals, with relationship type and provenance.
- **Encounter / InteractionEvent:** time- and place-bounded interaction evidence.
- **SocialTie:** time-aware relationship evidence derived from repeated interactions or explicitly represented relationships.
- **Camp / Settlement:** spatial/residential context, distinct from individual, household and group identity.

Do not implement every entity at once. First agree definitions, boundaries, identifiers, cardinalities and temporal rules. Keep the first implementation deliberately small.

## 4. Work sequence

### Stage A — Definitions and boundary rules
- Define operational criteria for persistent social affiliation.
- Distinguish group, community, party, household, kin group, camp and encounter.
- Define joining, leaving, temporary absence, group fission, merger, dissolution and continuity of identity.
- Clarify whether and how an individual can hold multiple group affiliations.
- Specify how outsiders, visitors and temporary associates are represented.

### Stage B — Minimal entity and event model
- Draft entity definitions and relationships.
- Specify time-bounded membership and event records.
- Keep individual, household and camp location identifiers separate.
- Define which values are authoritative state and which are derived diagnostics.
- Specify invariants and edge cases before implementation.

### Stage C — API contracts and verification design
- Apply API-01 to every public module interface.
- Define tests for membership lifecycle, party switching, group fission/merger, household independence, kin links across groups, outsiders and sparse/solitary patterns.
- Define deterministic seeded test cases and property-based invariants.
- Preserve V1/V2 and V2.0.6 baseline behaviour.

### Stage D — Minimal implementation and exploratory runs
- Implement only the smallest approved social-group foundation.
- Do not introduce complex ecological or cultural mechanisms merely to create desired group stability.
- Add diagnostics for group persistence, membership turnover, party size/duration, time alone, outsider interaction, group fission/merger and household/group overlap.
- Run controlled exploratory experiments and inspect unexpected behaviours before adding mechanisms.

### Stage E — Scientific expansion
Consider demographic, ecological, reproductive, care, exchange, cultural-transmission and inter-group mechanisms only through explicit hypotheses, evidence review and controlled incremental design. Multifactorial designs must examine interactions rather than relying only on one-factor-at-a-time tests.

## 5. Required scientific safeguards

- Treat comparative primate cases as tests of representational flexibility, not literal templates for human evolution.
- Do not infer group membership from shared range or kinship alone.
- Do not infer that a group has persisted merely because its identifier remains; measure affiliation and organisational continuity.
- Distinguish within-group from between-group interactions.
- Separate group-level outcomes from household-level and population-level outcomes.
- Do not assume that food scarcity necessarily produces solitary behaviour or abundance necessarily produces cohesive groups.
- Treat disease and warfare, if later introduced, as experimental mechanisms rather than assumed causes of inequality.
- Record unimplemented mechanisms as proposals, not executable experimental factors.

## 6. Initial deliverables

1. A reviewed glossary and operational definitions.
2. A conceptual entity-relationship model.
3. A lifecycle/state-transition specification for groups and memberships.
4. A minimal API contract set and test matrix.
5. A diagnostics specification.
6. A staged implementation proposal with explicit exclusions and release gates.

## 7. Open decisions — do not silently resolve

- Whether initial groups are explicitly kin-based or general cooperative affiliations.
- Minimum evidence and duration required to identify persistent affiliation.
- Whether multiple simultaneous group memberships are allowed.
- How group identity persists through fission, merger and replacement.
- Whether parties can span persistent communities.
- How adoption, incorporation of unrelated individuals and temporary visitors work.
- Which group-level resources are pooled, and how that relates to household storage and consumption.
- Which mechanisms belong in the first implementation versus later scientific releases.

## 8. Scope boundary

This workplan does not authorise changes to V2.0.6 or other historical baselines. It does not claim that the proposed architecture is already implemented or that any of the open decisions have been settled. The first task is to produce and review the definitions and boundary rules, then update the V3 decision register only when the user explicitly accepts a decision.

## 9. Immediate next task

Prepare a concise **V3 social-organisation glossary and boundary specification** covering group/community, party, household, kin group, camp/settlement, membership, social tie and encounter. Use concrete edge cases, including chimpanzee-style fission-fusion association and relatively solitary social arrangements, to test whether the definitions are coherent without hard-coding species-specific templates.


## 10. Progress update — 21 December 2026

The initial definitions and boundary glossary have been drafted. The first conceptual entity/relationship model and provisional group/party lifecycle rules have also been written. API-01 Draft 001 and Test Matrix 001 now describe the executable vertical slice.

To obtain early feedback rather than defer implementation, a Python registry prototype has been added under implementations/python/src, with tests under implementations/python/tests. A second diagnostics module derives group-size histories, party participants, party-to-group affiliation profiles and membership durations from the explicit records. Synthetic schedules exercise a persistent community with changing parties, a cross-group party and a participant with no persistent group affiliation.

A draft PR (#41) is open against main. The prototype and its rules remain provisional. V2.0.6 is unchanged. The immediate engineering task is to complete the CI/test review, improve uncovered branches and validate failure atomicity. The immediate scientific task is to inspect whether the diagnostics genuinely distinguish persistent affiliation from temporary association, and whether the synthetic schedules expose missing concepts.


## 11. Engineering feedback loop — validation checkpoint

At code commit 1110268df7203d1dd33d2f876958f744fe68fe5c (the latest tested code revision before the subsequent documentation-only updates), the V3-focused GitHub Actions workflow completed successfully:
- 22 tests passed across the registry and diagnostics suites.
- 100% line coverage and 100% branch coverage across the two prototype modules.
- Python source, tests and example compiled successfully.
- The deterministic group-dynamics probe executed successfully and emitted the expected group-size and party-affiliation summaries.

An early prototype review led to two useful refinements:
1. Membership episodes now have stable, monotonic IDs, and join/leave events carry those IDs. Diagnostics retain episode identity, start, observed end and duration, so rejoining does not collapse separate affiliation episodes.
2. Returned records are immutable snapshots; state changes replace stored records. Failed operations are tested for state/event-log atomicity.

These results establish engineering consistency for this small vertical slice. They do not validate a social theory, identify causal mechanisms, or show that the synthetic schedule resembles a real population. The next feedback step is to challenge the conceptual assumptions and introduce behavioural mechanisms only after they have explicit scientific hypotheses.


## 12. Next scientific-design task

Review the candidate affiliation hypotheses in V3_GROUP_AFFILIATION_MECHANISM_HYPOTHESES_2026-12-21.md. The first behavioural prototype should be a replaceable policy experiment, not a universal group-formation algorithm. Compare explicit-membership baseline with a small number of candidate signals (recurrent association, cooperation, care, ecological coordination and kinship as one signal), and design synthetic counterexamples before choosing an initial mechanism.

Do not implement a candidate as part of the scientific model until its inputs, time window, transition rule, expected observable consequences and falsification tests are explicit and the user has approved the mechanism. The purpose of the next code increment is to compare alternative policies using the same event and diagnostics infrastructure.
