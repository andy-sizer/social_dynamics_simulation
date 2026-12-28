> **Library source snapshot — 28 December 2026.** Preserved as a historical precursor proposal. It records an earlier household/extended-family-first direction. The later group-first conceptual proposal is recorded in [Groups, Kinship and Household Emergence](../../../research-direction/GROUPS_KINSHIP_AND_HOUSEHOLD_EMERGENCE.md). These are design discussions, not approved implementation specifications; the later proposal develops and qualifies the earlier unit hierarchy.

# V2.0.6 design note: household / extended-family unit

Date: 2026-12-20
Status: Proposed design direction; requires explicit design approval before implementation.

## User direction
The user considers modelling at the level of a household or extended family a good compromise, in response to concern that the current global population regulator operates at the wrong level.

## Proposed conceptual distinction
- Individuals remain the units for individual attributes and events: age, health, births, deaths, skills and other personal characteristics.
- Households are the primary operational units for co-residence, resource management, consumption, sharing, storage and household-level demographic consequences.
- Extended families / kin networks may span multiple households. They should not be conflated with households merely because kinship is relevant.
- Any external intervention should be explicitly defined at household/family level, with a stated selection rule, purpose and behavioural mechanism.
- Total population should emerge from individual demographic events occurring within households, not be silently held at a global target.

## Important safeguards
1. Do not implement a replacement regulator yet.
2. Keep the existing global regulator available only as a clearly labelled experimental control/treatment if needed for comparability.
3. Allow natural population decline and extinction in unregulated experiments; record extinction as an outcome, not as a zero inequality observation.
4. Do not assume households are nuclear families or that all kin co-reside.
5. Household formation, splitting, merging and migration require explicit mechanisms before household counts can be interpreted as emergent lifecycle outcomes.
6. No production model code or RNG call sequence is changed by this design note.

## Open design questions
- Is the household the primary unit for demographic decisions, or is the extended family/kin network the decision unit where relatives span households?
- Which mechanisms are endogenous household decisions, and which are external community/institutional interventions?
- What household lifecycle events are in scope: formation, splitting, merging, migration, adoption/guardianship, and dissolution?
- What should happen when a household loses all members, and how are remaining resources handled?

## Immediate recommendation
Before further measurement-only work or implementation, define the household/family ontology and the role of the global regulator in a revised experimental design. Keep the current V2.0.6 model and its findings unchanged until that design is reviewed and approved.
