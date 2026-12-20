# Social Dynamics Simulation — Research Direction and Next Steps

**Date:** 20 December 2026  
**Status:** Agreed research direction; conceptual and provisional, not an implementation specification.

## 1. Central research purpose

The central interest of the Social Dynamics Simulation is the **dynamics of social organisation**: how social structures emerge, persist, change, and break down.

The project should investigate:
- Under what conditions do social systems become stable?
- What different forms of stability exist, and at what levels?
- How long do stable arrangements persist?
- What processes maintain them, transform them, or cause their breakdown?
- What replaces a structure when it breaks down?

Stability must be an outcome to investigate, not a property imposed by the model. Removing a global population regulator does not guarantee stability. The model should allow growth, decline, collapse, cycles, persistence, and changing social structures to emerge from its mechanisms.

## 2. Distinguish forms and levels of stability

Population stability must not be confused with social stability. Candidate levels include individuals, kin networks, social groups, households, population, social system, and inter-group relations.

A key distinction is **structural continuity versus continuity of membership**. A group may retain identity and organisation while its original members are replaced across generations. Conversely, population size may remain constant while groups repeatedly form, split, merge or disappear.

## 3. Social groups as a central modelling focus

The next major modelling stage should represent social groups explicitly. Initial groups may often consist exclusively of relatives, while a smaller proportion may include non-relatives. Prevalence of mixed groups and the proportion of non-relatives within them should be experimentable parameters, not fixed universal assumptions.

Group composition may change through birth, death, joining, departure, partnership, adoption/social affiliation, refuge, cooperation, migration, fission and merger. Kinship, social relationships and group membership are distinct concepts; being related should not automatically determine membership.

Households may emerge as residential and resource-sharing units within or from groups. Their relationship to groups and extended kin networks remains to be developed.

## 4. Incremental model development

The user prefers discussing, implementing and testing group mechanisms incrementally, observing behaviour in simulations and revising the model in light of results.

For each increment:
1. State the mechanism and scientific question.
2. Identify assumptions and experimental parameters.
3. Add appropriate tests and diagnostics.
4. Run controlled simulations against the preceding baseline.
5. Examine expected and unexpected behaviour.
6. Retain, revise or reject the mechanism based on evidence.
7. Preserve prior releases and reproducibility.

The simulation should help develop theory. Do not require every question to be settled before experimentation, but do not explain away unexpected results or add mechanisms without evidence and review.

## 5. Version sequence and status correction

V2.0.6 is now formally released and is the current scientific baseline. The release is published as `V2.0.6`, with tag `V2.0.6` pointing to commit `5f32c1d8ef680013196834907aced7cd614878de`.

The earlier proposal to establish V2.1.0 as the next group-modelling stage remains a planning proposal. V2.0.7 is being used for documentation governance and Library-to-Git migration; it does not authorise changes to V2.0.6 model mechanisms or pre-empt the eventual scientific scope/version boundary.

A future V3 should not be treated as a single enormous redesign or a prerequisite for all experimentation. It may emerge through successive tested improvements.

## 6. Geography as a future dimension

Geography should create opportunities and constraints, not dictate social outcomes. Rivers, seas and large lakes deserve particular attention alongside mountains, forests, deserts, plains and wetlands. Effects may include water and food availability, transport, movement costs, barriers, settlement, isolation, contact and exchange. Physical geography remains an open design question.

## 7. Research discipline

The overarching theme is **the emergence, maintenance, transformation and breakdown of social organisation**. Demography, kinship, cooperation, resource-sharing, inequality, geography and inter-group relations should be studied as interacting processes.

Do not build stability into the model through a global regulator and then mistake the imposed outcome for an emergent property. Where regulators or interventions are used experimentally, identify their effects explicitly.

## 8. Open questions

- Formal definition and identity of a social group.
- How group membership is acquired, maintained and lost.
- How kinship, partnership, adoption/social kinship and non-kin affiliation interact with membership.
- Initial group composition and mixed-group parameter distributions.
- Mechanisms of group growth, fission, merger, migration and dissolution.
- How households emerge and relate to groups and extended kin networks.
- Which forms of stability and breakdown should be measured first.
- How geography should be represented and introduced in the roadmap.
- Final scope and version boundary for the first group-modelling increment.

This document records research direction; it does not resolve open design questions or authorise implementation.
