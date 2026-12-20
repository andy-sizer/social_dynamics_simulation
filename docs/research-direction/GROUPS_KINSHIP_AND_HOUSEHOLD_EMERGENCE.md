# Groups, Kinship and Household Emergence

**Discussion date:** 20 December 2026  
**Status:** Exploratory design direction; not an approved implementation specification.

## Emerging proposal

Consider broader social groups as an initial social unit rather than assuming households as the starting unit. Groups may often correspond to extended families, while smaller households could emerge later through reproduction, growth, division and reorganisation.

Successful reproduction can contribute to household emergence, but reproduction alone does not imply separate households. Residential fission, dispersal or reorganisation is also required.

## Keep three concepts distinct

1. **Kin group / extended family:** individuals connected by descent or other explicitly modelled family relationships. Kin can span multiple residential groups or households.
2. **Social group:** individuals who cooperate and organise some part of their social life together. A group may be kin-based but need not be exclusively so.
3. **Household:** a residential and resource-management unit whose members share a dwelling or camp and commonly organise consumption, storage and daily production.

These concepts may overlap strongly in an early model, but must not be treated as synonyms or forced to remain identical.

## Candidate developmental sequence

- Individuals reproduce, age and die; births establish parent-child links and, over generations, wider kin relationships.
- Individuals participate in social groups that provide cooperation, mutual support and shared access to resources.
- Groups change in size and composition as generations mature, individuals form partnerships, migrate, join or leave groups, and resource conditions change.
- Under specified social, demographic or ecological conditions, a subgroup may separate or reorganise into a distinct residential unit.
- Such residential units become households, while kinship ties can continue across them.
- Group fission, household formation and other reorganisation should be explicit processes, not inferred automatically from population growth.

## Candidate mechanisms to investigate incrementally

- Maturation and capacity for independent residence.
- Partnership or other socially recognised routes to forming a residential unit.
- Resource access and carrying constraints.
- Group size, cohesion, conflict or coordination costs.
- Cultural rules governing residence, inheritance and group membership.
- Voluntary or forced dispersal, migration, fission and possible re-merging.

Do not assume all mechanisms at once. Introduce them as explicit hypotheses and test them.

## Architecture implications

- Individuals remain the units for age, health, births, deaths, skills and individual attributes.
- Social groups are a candidate primary unit for cooperation and collective organisation.
- Households are residential/resource units, potentially nested within or formed by fission from larger groups.
- Kinship is represented through relationships between individuals, allowing kin to span groups and households.
- Group membership, residence and kinship must be separately addressable.
- The global population regulator is not a default demographic mechanism. Any external intervention should be separately specified at the level where it acts.

## Open questions

1. Are initial groups explicitly extended-family/kin groups, or general cooperative groups that may become kin-dominated?
2. What minimum kinship links are required initially?
3. What conditions trigger residential fission and household formation?
4. Can individuals join or leave groups independently, or move as family/subgroup units?
5. Can groups merge, and can households split without splitting the wider social group?
6. What is the relationship between group-level resource pooling and household-level storage/consumption?
7. How should non-kin cooperation, adoption and incorporation of unrelated individuals be represented?

No code, model rules, RNG usage, transition ordering or V2.0.6 results are changed by this conceptual note.
