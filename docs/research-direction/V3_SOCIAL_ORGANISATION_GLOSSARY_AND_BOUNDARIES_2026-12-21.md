# V3 Social Organisation Glossary and Boundary Specification

**Date:** 21 December 2026  
**Status:** Draft for review; operational proposal, not a frozen decision or implementation contract.  
**Parent workplan:** `V3_PHASE_1_GROUP_FOUNDATION_WORKPLAN_2026-12-21.md`

## 1. Purpose

This glossary separates social affiliation, temporary association, residence, kinship and observed interaction. The definitions are intended to prevent the model from treating co-location, kinship, household membership or a single encounter as interchangeable with social-group membership.

A group is a social phenomenon to be represented and measured, not merely a convenient container for agents.

## 2. Core terms

### Individual
A person/agent with their own demographic state, attributes, location and event history. An individual may have relationships and memberships that change over time. Individual identity persists through movement between households, camps, parties and social groups unless an explicit death/identity rule says otherwise.

### Social group
A set of individuals linked by persistent social affiliation over a period of time. Affiliation implies some meaningful pattern of mutual recognition, preferential association, tolerance, cooperation or shared social organisation. It is not established by proximity, shared territory, common ancestry or one interaction alone.

The definition is operational: the model must specify how affiliation is represented and what evidence or rules maintain, change or terminate it. No universal numerical threshold is assumed at this stage.

### Community
A persistent social group identity that can continue despite temporary changes in who is physically together. The term is useful where members regularly form smaller parties while retaining a wider affiliation. In implementation, `SocialGroup` may be the generic entity and `Community` a subtype or label only if a later specification justifies that distinction.

### Party / subgroup
A temporary association of individuals who are together or interacting for a particular interval or activity. A party may be composed mainly of members of one community, may include members of several groups, or may include outsiders. A party is not automatically a new persistent social group.

### Group membership
A time-bounded affiliation between an individual and a social group. Membership records should include start/end or effective intervals and a reason/provenance where useful. Temporary absence from a party or camp does not automatically terminate group membership.

### Household
A residential and resource-management unit whose members share some combination of dwelling, routine residence, consumption, production, storage or care. The exact criteria may vary by model scope and culture. A household is not synonymous with a social group or kin group. One social group may include multiple households; a household may include non-kin.

### Kinship relationship / kin group
A relationship between individuals based on explicitly represented descent, parentage, partnership, adoption or another defined kin relation. A kin group is a set/network of individuals connected by such relationships. Kinship can cross household, party, camp and social-group boundaries. Kinship alone neither proves nor is required for social-group membership.

### Camp / settlement
A spatially defined place or residential location used by individuals and/or households. Co-presence at a camp is evidence of location, not sufficient evidence of social affiliation. An individual may be away from their household's usual location or camp; location identifiers must remain distinct across Individual, Household and Camp.

### Encounter
A bounded event involving individuals at a time and place. An encounter may include group members, outsiders or individuals from multiple groups. A single encounter does not by itself establish persistent affiliation.

### Interaction event
A recorded action or exchange between one or more individuals, with time, type, direction and relevant intensity/context where supported. Examples may include grooming, food sharing, cooperation, conflict, communication, care or exchange. Events are evidence about relationships; they are not themselves necessarily persistent ties.

### Social tie
A time-aware representation of a relationship or recurring pattern of interaction between individuals. A tie may be directed or undirected, positive, negative, multiplex or context-dependent. It should not be inferred from a single event unless the model explicitly defines that event as establishing a relationship.

### Outsider / visitor
An individual who participates in an encounter or party but is not currently affiliated with the focal persistent group. This distinction permits intergroup contact without automatically changing membership.

## 3. Boundary rules

1. **Co-location is not membership.** Two individuals at the same camp or feeding location are not necessarily members of the same group.
2. **Kinship is not membership.** Close relatives may belong to different groups or households; unrelated individuals may share group affiliation.
3. **Household residence is not group identity.** Household membership does not automatically create or terminate social-group membership.
4. **Party participation is temporary association.** Joining a party does not automatically mean joining its members' persistent community.
5. **Temporary absence is not necessarily departure.** An individual may forage, travel, visit, disperse temporarily or be absent while retaining group affiliation.
6. **Outsider contact is not incorporation.** An encounter with a group does not automatically make an outsider a member.
7. **Persistent affiliation requires continuity evidence or an explicit rule.** Continuity may be maintained through repeated association, recognition, preferential treatment, cooperation, tolerance or other modelled signals.
8. **Group identity must be distinguished from membership continuity.** A group may persist through membership turnover; an unchanged identifier alone is not evidence that the social group remains viable.
9. **Fission and merger require explicit semantics.** The model must say whether a fission creates two successor groups, whether one retains the original identity, and how ties/memberships transfer. Merger must likewise define predecessor/successor identity.
10. **No universal cohesive-group assumption.** The model must allow individuals with sparse ties, low group affiliation or extended solitary periods.

## 4. Illustrative cases used to test the definitions

### Case A — Fission-fusion community
A set of individuals maintains a persistent community identity while forming different temporary parties over time. Party composition changes frequently. Individuals may spend time alone or with outsiders. The definitions should represent one continuing community plus many time-bounded parties, without treating each party change as group fission.

### Case B — Relatively solitary social arrangement
An individual spends substantial time alone but has recurring social contacts, including mating, maternal, territorial or other interactions. The definitions must allow dyadic ties and encounters without forcing the individual into a cohesive community. Whether the individual belongs to a persistent group remains an empirical/modelled question.

### Case C — Kin across households
Adult siblings live in separate households but maintain strong ties and cooperate periodically. They may or may not belong to the same social group; kinship and group affiliation are separately represented.

### Case D — Non-kin in one household
Unrelated individuals share residence and resource management. They form one household but may have weak, strong or changing affiliation with a wider social group.

### Case E — Visitor at a camp
A visitor joins a camp's meal or cooperative activity once. This creates an encounter/interaction record, not automatic household or group membership.

### Case F — Temporary absence
A group member leaves the camp for a prolonged foraging trip and joins a temporary party. The individual remains a group member unless explicit departure/fission criteria are met.

### Case G — Group fission
A subgroup repeatedly coordinates, maintains internal ties and begins operating independently. The model should not split the group merely because the subgroup is physically distant once. Fission requires a defined persistence/organisation rule and a recorded transition.

### Case H — Membership turnover
Several members die or leave and new individuals are incorporated, while core affiliation and shared organisation continue. Group continuity may persist despite substantial turnover.

## 5. Evidence and measurement candidates

Potential evidence for affiliation includes:
- repeated association, adjusted for opportunities to meet;
- preferential association compared with other available individuals;
- repeated affiliative or cooperative interaction;
- mutual recognition, tolerance or differentiated insider/outsider treatment;
- coordinated action or shared defence;
- continuity of interaction networks over time;
- repeated incorporation into parties and social activities.

Potential diagnostics:
- group duration and continuity;
- membership persistence, entry, exit and turnover;
- party size, duration, composition and switching;
- time alone, with group members and with outsiders;
- tie persistence, density and strength;
- within-group and between-group interaction rates;
- overlap and divergence among group, household, kin and camp membership;
- rates and causes of group fission, merger, dissolution and replacement.

These are candidate measures. The first implementation should choose a small subset that can be computed reliably from recorded events.

## 6. Minimum conceptual data requirements

Before coding, the design should be able to answer:

- Who is affiliated with which persistent group at a given time?
- Which party was an individual part of at a given time?
- Which household and camp/location did an individual occupy at that time?
- What kinship relationships connect two individuals?
- What encounters and interaction events occurred, and between whom?
- Which ties are explicit state and which are derived from event history?
- What event caused membership or group identity to change?

A minimal data model should use time-bounded records for membership and association. Derived counts (such as group size) should be calculated from membership records rather than maintained as duplicate authoritative state.

## 7. Unresolved design decisions

The following must remain open until reviewed and explicitly accepted:

- minimum duration or evidence threshold for persistent affiliation;
- whether simultaneous membership in multiple persistent groups is allowed;
- whether group affiliation is voluntary, rule-based, inferred or hybrid;
- how group identity is handled through fission, merger and replacement;
- whether parties can span groups and whether parties need their own persistent identifiers;
- how adoption, incorporation and temporary visitors are distinguished;
- which social ties are stored explicitly versus derived from events;
- how to represent overlapping or nested affiliations without imposing a single hierarchy.

## 8. Recommended next review

Review the glossary and each illustrative case against the project's research goals. Resolve definitions before choosing database schemas or transition algorithms. Once accepted, record each decision and provenance in V3-DEC-REG-001 and update V3-DOC-007. Only then draft the first API contracts and test matrix.
