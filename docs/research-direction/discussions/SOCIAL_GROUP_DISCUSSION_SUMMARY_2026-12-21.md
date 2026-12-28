# Social Dynamics Simulation — Discussion Summary

**Date:** 21 December 2026  
**Area:** V3 scientific model and software architecture  
**Status:** Discussion summary; principles endorsed by the user, not yet a complete implementation specification.

## Purpose

Record the discussion about what the simulation should mean by a social group, informed by comparative examples of gorilla, chimpanzee and orangutan social organisation.

## Main conclusion

A social group should be represented as a **persistent pattern of social affiliation**, not simply as people who are physically together, live in one place, are related, or cooperate continuously.

Physical co-presence is one possible observation of social association, but it is not the definition of membership. A member can remain affiliated with a community while temporarily travelling or associating in a smaller party. Conversely, sharing a location or encountering members of another group does not by itself establish membership.

## Comparative insight

The primate examples illustrate a range of possible social arrangements rather than fixed templates:

- **Cohesive grouping (gorilla-like):** members are commonly together and the group is a relatively stable day-to-day unit.
- **Fission–fusion grouping (chimpanzee-like):** a persistent community contains temporary, changing parties; party membership and community membership are different things.
- **Dispersed or semi-solitary sociality (orangutan-like):** persistent social life may consist of maternal bonds and sparse or intermittent relationships, without a continuously cohesive group.

These are comparative reference cases. The model should allow variation within populations and should not force human groups into any one primate pattern.

## Distinctions to preserve in the model

Keep these dimensions separate, while allowing them to influence one another:

1. **Social organisation:** composition and size of social units.
2. **Social structure:** the pattern and quality of relationships and interactions.
3. **Mating/reproductive system:** who reproduces with whom.
4. **Care system:** who provides care to whom.

Also keep separate entity concepts for individuals, kinship, social groups/communities, temporary parties/subgroups, households, camps/settlements and interest groups. None should be treated as a synonym for another.

## Proposed conceptual/software entities

- `SocialGroup` or `Community`: persistent affiliation identity.
- `GroupMembership`: time-bounded affiliation of an individual to a group, with start/end and status as appropriate.
- `Party` or `Subgroup`: temporary association that can form, change composition and dissolve while the wider community persists.
- `PartyMembership`: time-bounded participation in a party.
- `SocialTie` and/or `InteractionEvent`: time-aware evidence of relationships and interactions, with type and measured attributes where justified.
- `Encounter`: optional event for a time- and place-bounded meeting involving members, non-members or multiple groups.

For an initial implementation, explicit membership records and simple temporary-party records are preferable to requiring sophisticated network inference. Network methods can later help analyse or infer communities if evidence and research needs justify them.

## Evidence that may inform group affiliation

Potential indicators include repeated association over time, association frequency/duration adjusted for opportunity, recurring affiliative or cooperative interactions, persistent network ties, coordinated activity, recognition/tolerance and differentiated treatment of insiders and outsiders. Shared range or territorial behaviour may matter in some systems. No single indicator should be treated as universally necessary or sufficient; group boundaries are operational hypotheses to be tested against the research question and evidence.

Kinship is neither necessary nor sufficient for group membership. Shared range is also insufficient on its own.

## Ecological and social mechanisms to keep distinct

The model should allow group structure to respond to interacting conditions rather than hard-coded rules. Relevant factors include food abundance, patchiness, predictability and spatial dispersion; travel and feeding competition; predation and collective defence; mate access and reproductive competition; infant care and alloparenting; disease/density costs; territorial defence and intergroup competition. Effects may vary by sex, age, reproductive state and ecological context.

Experiments should examine interactions among these factors (factorial or fractional-factorial designs where appropriate), not rely only on one-factor-at-a-time changes.

## Diagnostics and research questions

Useful diagnostics include group size and membership persistence/turnover; party size, duration and composition; party switching; time spent alone, with affiliates and with outsiders; tie persistence and network density; within- versus between-group interactions; and relationships among affiliation, kinship, household and location.

A major open research question is whether human social evolution involved not only changes in group size, but an increased capacity to maintain meaningful relationships across larger social networks, including with non-kin and people not physically present. This remains a question to investigate, not an assumed conclusion.

## User endorsement and scope

The user agreed with the recommendations in the discussion. This endorses the conceptual direction: persistent social affiliation as the basis for group identity; explicit separation of community membership from temporary party participation; and separation of social organisation, social structure, reproductive systems and care systems.

This endorsement does **not** yet freeze field-level schemas, behavioural rules, parameter values, inference algorithms or implementation details. Those require later specification and testing. This work concerns V3 design and does not change V2.0.7 or its release status.

## Relationship to other project documentation

This summary supplements:

- `GROUP_MODEL_DESIGN_PROPOSAL_2026-12-21.md`
- `PRIMATE_COMPARATIVE_SOCIALITY_ADDENDUM_2026-12-21.md`

The addendum contains the expanded comparative rationale and supporting research references. This summary captures the decisions and implications of the discussion in a concise, durable form.

---

**Migration note (28 December 2026):** Preserved as a historical conceptual discussion record from the ChatGPT Library. It is not an approved model specification or implementation authorisation. GitHub is the authoritative location for any future updates.
