# Social Dynamics Simulation — Group Model Design Proposal

**Date:** 21 December 2026  
**Status:** Design proposal for discussion; not an approved implementation specification.  
**Scope:** Candidate group-centred architecture and staged implementation direction. This document does not authorise changes to V2.0.7 or retrospectively alter earlier model results.

## 1. Research purpose

Make the emergence, persistence, transformation and breakdown of social groups a central object of study. Groups must be dynamic social systems, not static containers or synonyms for households, kin groups, settlements or populations.

The model should investigate how social organisation emerges from individual lives, relationships, cooperation, competition, resource conditions, movement and demographic change. Stability is an outcome to measure, not a property to impose.

## 2. Core conceptual entities

Keep these entities distinct:

- **Individual:** unit of demography and individual attributes (birth, age, sex, health, fertility, mortality, skills, preferences, location).
- **Relationship:** a time-aware connection between two or more individuals, with a defined type and provenance.
- **Kinship network:** genealogical and social-parent relationships derived from or recorded between individuals. Kinship can span groups and households.
- **Social group:** continuing association among individuals involving some combination of interaction, cooperation, identity, shared activity or collective organisation.
- **Household:** residential and/or domestic resource-management unit. A group may contain multiple households; household membership need not equal group membership.
- **Settlement/camp:** spatial place or temporary/permanent aggregation. It is not automatically a social group.
- **Association/interest group:** potentially overlapping affiliation around work, exchange, ritual, defence, politics or other shared interests. Defer multi-membership complexity until the basic group model is validated.

An individual may be kin to someone outside their group, share a household with a non-kin person, or belong to a social group without being related to its members. Do not infer one relationship from another.

## 3. Individual and demographic attributes

Minimum candidate individual fields:

- stable `individual_id`;
- date/time of birth and, if applicable, death;
- sex as required by the demographic/reproductive mechanisms, with the representation documented explicitly;
- age derived from simulation time and birth time, not maintained as a drifting counter;
- health/survival state;
- reproductive state and relevant fertility parameters;
- current location identifier;
- optional attributes added only when a mechanism uses them (skills, preferences, status, resources, etc.).

Group counts (total, male/female counts, age bands, children, reproductive-age adults, older adults, dependency measures and age distributions) should be calculated from active members. Avoid separately stored counters that can drift out of sync. Age bands should be configurable analytical categories, not fixed social roles.

## 4. Relationship model

Represent relationships as explicit, time-aware records, rather than a large collection of manually maintained kinship labels.

Candidate relationship types:

- biological parent-child (directed; normally up to two recorded biological parents, with unknown parentage allowed);
- social/adoptive parent-child;
- partnership (time-bounded, with relationship form not assumed to imply co-residence or reproduction);
- other explicit social ties where a model mechanism requires them.

Derive sibling, half-sibling, grandparent, aunt/uncle, cousin and other genealogical classifications from parentage. Distinguish biological parentage, social parenthood and partnership. Record start/end times and provenance for relationships that can change. Do not create every possible pairwise kin label as independent mutable data.

## 5. Group membership and identity

Use a separate membership entity with at least:

- `individual_id`, `group_id`;
- start time and optional end time;
- membership status;
- entry/exit reason or event reference;
- primary/secondary/associated role only if and when overlapping membership is implemented.

Initial implementation may constrain an individual to one primary group at a time, while keeping the schema capable of later overlapping affiliations. Membership must not be inferred from kinship, household or location. Group identity can persist while membership changes; record group lineage across fission and merger rather than treating identity as identical to a fixed member list.

Potential membership events include birth/assignment, joining, partnership-related movement, adoption/incorporation, refuge, migration, departure, fission, merger and dissolution. These are candidate mechanisms, not all initial requirements.

## 6. Group properties and mechanisms

Do not initially compress group behaviour into one arbitrary cohesion score. Track observable mechanisms separately, where supported:

- interaction frequency and network connectivity;
- cooperation and mutual assistance;
- resource pooling/contributions and sharing;
- trust or social attachment, if operationally defined;
- conflict and competition;
- collective action/defence and coordination;
- leadership, influence, status and authority only as explicit later mechanisms;
- group size, composition, age structure, kin density and non-kin share as derived diagnostics.

A property should be included as a state variable only if it affects a defined process or is an explicitly measured outcome. Avoid decorative attributes with no behavioural or analytical role.

## 7. Resources, households and geography

Separate resource access from ownership/control and from household consumption. Candidate levels are individual, household, group and shared environmental pool. Avoid double-counting the same resource across levels.

Households are separate residential/domestic resource units. A group can contain several households; household membership can include non-kin. Household formation requires more than successful reproduction: plausible mechanisms include maturation, partnership or other residence arrangements, resource access, crowding/coordination costs, cultural rules, dispersal and group fission. Introduce these as testable hypotheses, incrementally.

Keep `Individual.location_id`, `Household.location_id` and `Camp/Settlement.location_id` semantically distinct. Geography should constrain movement, access, contact and settlement opportunities without dictating social outcomes.

## 8. Candidate software architecture

Prefer explicit domain entities and event-driven state transitions, with pure derivation/query functions where practical.

Suggested modules (names illustrative):

- `individuals`: creation, lifecycle, demographic attributes and derived age;
- `relationships`: parentage, partnership and social ties; kinship queries;
- `groups`: group identity, state and lifecycle;
- `membership`: membership records and join/leave transitions;
- `households`: residential and domestic resource units;
- `resources`: resource pools, access, contributions, storage and consumption;
- `spatial`: locations, movement and distance/access constraints;
- `processes`: demographic, social and ecological mechanisms that propose events;
- `simulation_engine`: deterministic event ordering, time advancement and orchestration;
- `diagnostics`: group and population statistics, lineage and stability measures;
- `measurement`: experiment outputs and reproducibility metadata.

Use stable IDs and explicit references, not nested copies of individuals inside group objects. Groups should refer to membership records; relationship records should refer to individual IDs. Derived summaries should be computed from canonical state. Avoid circular ownership of state between modules.

A transition should validate preconditions, apply a defined event, preserve invariants and emit diagnostics. Randomness should be passed through the established reproducible RNG interface; do not let domain modules create hidden random generators. Public module interfaces require API contracts and tests.

## 9. Core invariants and validation

At minimum test:

- every active membership references an existing individual and group;
- an individual cannot have duplicate active primary memberships;
- membership intervals are valid and non-overlapping where exclusivity applies;
- deceased individuals do not participate in active processes unless a mechanism explicitly models historical ties;
- parent-child links are temporally plausible and do not create genealogical cycles;
- group size and demographic summaries equal counts derived from membership and individual state;
- fission partitions membership without loss or duplication;
- merger preserves all eligible members and records parent group lineage;
- dissolution leaves no orphaned active membership;
- household, group and location IDs are never conflated;
- resource transfers conserve quantities except where explicit production, consumption, loss or environmental flows apply;
- repeated runs with the same seed/configuration reproduce the same outcomes under the same execution contract.

Use unit, API-contract, property-based, integration, regression and statistical/reproducibility tests. Add tests with empty groups, one-member groups, simultaneous deaths, all-members-dead cases, migration, fission/merger collisions and invalid configurations.

## 10. Experimental parameters

Treat uncertain social assumptions as configurable experiment parameters, not universal constants. Initialisation should distinguish:

1. prevalence of mixed groups (fraction of groups containing at least one non-relative);
2. non-kin share within mixed groups;
3. initial group-size distribution;
4. kinship composition and age/sex composition distributions;
5. probability/rules for joining, leaving and incorporation;
6. conditions for fission, merger and dissolution;
7. group-level versus household-level resource pooling.

Define mixed-group metrics formally before implementation. For groups with several unrelated members, pairwise relatedness, proportion of members with at least one kin tie, and proportion of all member-pairs that are kin are different measures; do not conflate them.

## 11. Recommended incremental implementation sequence

1. **Group entity and membership only:** create stable group IDs, membership intervals, derived group size/composition and basic lifecycle accounting. No cohesion score or elaborate social rules.
2. **Genealogy:** add parent-child links and derived kinship queries; validate across generations.
3. **Initial composition experiments:** vary group-size, kin composition, prevalence of mixed groups and non-kin share independently.
4. **Membership dynamics:** introduce one mechanism at a time (joining/leaving or migration), with event records and diagnostics.
5. **Group fission and merger:** preserve lineage and membership accounting; examine persistence and reorganisation.
6. **Household emergence:** introduce a separate residential/resource entity and test alternative formation mechanisms.
7. **Cooperation and resource pooling:** add operationally defined mechanisms, compare group-level and household-level arrangements.
8. **Internal organisation and overlapping associations:** leadership, influence, status, interest groups and multiple affiliations only after simpler mechanisms are understood.

Each increment should state the scientific question, assumptions, parameters, tests and expected diagnostics; run controlled experiments against the prior baseline; inspect unexpected outcomes; then retain, revise or reject the mechanism. Do not implement all features in one large redesign.

## 12. Key measurements

Measure at multiple levels:

- group birth, death, lifespan and lineage;
- group size and composition distributions;
- kin density and non-kin participation;
- membership turnover and migration;
- fission/merger frequency and causes;
- household formation, size and persistence;
- resource access, pooling, inequality and shocks;
- within-group cooperation/conflict and between-group relations;
- structural continuity versus continuity of membership;
- population stability separately from group/social-system stability.

## 13. Open questions for design review

- Is an initial group a general cooperative association or normally a kin-based extended family, with mixed groups controlled experimentally?
- What minimum relationship model is needed in the first genealogy increment?
- Is one primary group per individual sufficient initially?
- What observable behaviour qualifies an association as a continuing group rather than a temporary interaction or co-location?
- Which resource flows are group-level and which household-level in the first experiment?
- What event rules and evidence should trigger fission, merger or dissolution?
- Which mechanisms should be introduced first after the minimal group/membership foundation?

## 14. Status and safeguards

This proposal develops the existing group-first research direction. It is not a final specification and does not settle the open questions above. It does not authorise code changes to V2.0.7, change the release baseline, or claim that any proposed social mechanism has empirical validation. The next step is design review and agreement on the smallest first implementation increment.