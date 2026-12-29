# V3 Scientific Scoping Review — Social Organisation, Demography and Inequality

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCI-SCOPE-001  
**Version:** 0.5 (environmental hazards and extreme events added)  
**Status:** PROPOSED — evidence synthesis and research framing; no mechanism or parameter approved for implementation  
**Branch:** `v3.0.4`  
**Date:** 27 December 2026  
**Authority:** Scientific scoping document; subordinate to explicit owner decisions in V3-DEC-REG-001  
**Related specification:** [V3-SCI-SPEC-001](V3_SCIENTIFIC_MODEL_SPECIFICATION_001.md)

## 1. Purpose

This review develops the scientific framing for V3.0.4 by reconciling the current specification proposal with the project's established research direction and a first pass through relevant empirical and theoretical literature.

The central research subject is **the emergence, persistence, transformation and breakdown of social organisation**. Inequality is a major outcome domain, but it is not the sole organising question and must not be treated as an inevitable endpoint.

The purpose of this review is to identify the model's explanatory levels, the main interacting process families, evidence constraints, research priorities and specification gaps that should be resolved before a canonical scientific model is assembled.

This is not a claim that the literature has been exhaustively reviewed. It is an initial scoping synthesis to guide a more systematic evidence register and owner decisions.

## 2. Primary research question

**How do demographic, relational, ecological and institutional processes generate and transform social organisation over time, and under what conditions do social structures persist, reorganise, expand, contract or disappear?**

The model should investigate this through linked questions:

1. How do individuals form and maintain social relationships, including kin and non-kin ties?
2. How do relationships produce, support or constrain social groups?
3. How do group identity, membership and organisation persist as members are born, die, join, leave or move?
4. Under what conditions do groups grow, split, merge, aggregate, disperse or dissolve?
5. How do households and residential units emerge, change and relate to wider kin and social networks?
6. How do reproduction, caregiving, life-course structure and demographic change affect these processes?
7. How do ecology, resource distribution, mobility, storage and technology shape opportunities and constraints?
8. How do cooperation, exchange, conflict, authority, institutions and cultural transmission alter group stability and organisation?
9. Under what conditions do differences in access, control, influence, status, risk and material outcomes emerge or persist?
10. Which patterns are robust across plausible assumptions, parameter ranges, initial conditions and model formulations?

The questions are deliberately conditional. They do not assume a universal sequence, a single stable social form, or one necessary cause of inequality.

## 3. Distinguish the levels of social organisation

The specification should avoid treating biological relatedness, social membership, residence and cooperation as interchangeable. These are related but distinct state domains.

| Level or relation | Proposed meaning | Important distinction |
|---|---|---|
| Individual | A person with a life course, capabilities, needs, relationships and agency | The unit for birth, ageing, mortality and individual attributes |
| Kinship network | Explicit genealogical and/or socially recognised kin relations | Kin can span households, camps and social groups |
| Social group | A socially meaningful and persistent or episodic collective with recognised membership or identity | Need not be exclusively kin-based or co-resident |
| Household | A residential and/or provisioning unit, with the exact operational definition to be decided | Not automatically a biological family or a whole social group |
| Camp / settlement | A spatially situated residential aggregation | May contain multiple households and changing membership |
| Party / task group | A temporary or recurring coordination unit for a specific activity | Membership can differ from residential or social-group membership |
| Relationship / interaction network | Typed ties and observed interactions among individuals and collectives | Relationship, interaction and affiliation are not the same thing |
| Region / environment | Spatial context, ecological conditions, resource fields and connectivity | Creates constraints and opportunities, not predetermined social outcomes |

Group identity and group membership require separate treatment. A group may persist while its membership changes substantially; conversely, a population of similar size may experience repeated group formation, fission, merger and dissolution. The model should therefore track at least:

- group identity and lineage/continuity, where defined;
- membership episodes and membership transitions;
- group size and composition;
- internal structure, roles and decision arrangements, where modelled;
- external relationships and interaction opportunities;
- group formation, fission, merger, reconstitution and dissolution events.

The identity rule itself remains a scientific decision. It should not be inferred from a shared location, common ancestry, a fixed membership threshold or a software identifier alone. Earlier project research direction also proposes testing whether initial groups are predominantly kin-based, with a smaller proportion containing non-relatives. This is a candidate experimental hypothesis, not a universal starting assumption. Two distinct factors are needed: (a) the prevalence of mixed groups among all seeded groups, and (b) the non-relative share within each mixed group. These dimensions must not be collapsed into one parameter. Initial composition should be allowed to change through later approved membership processes.

## 4. Main interacting process families

The first scientific model should be designed around modular process families whose causal assumptions and state changes can be independently inspected.

### 4.1 Demography and life course

Birth, maturation, ageing, mortality, partnership, caregiving, parent-offspring relations, household formation and migration alter the population from which social organisation emerges. These processes should be represented as demographic and social mechanisms, not hidden population corrections.

A research hypothesis worth investigating is that reproductive strategies and associated patterns of partnership, parental investment and caregiving may influence group emergence, composition and persistence. This is an open research question only. It does not approve reproductive strategies, sex/gender categories, fertility rules or any particular family structure for implementation. Biological variables and culturally defined social roles must not be conflated.

### 4.2 Kinship, affiliation and social networks

Kinship can shape trust, support, residence and cooperation, but social ties also extend beyond close biological relatives. Networks may connect otherwise separate residential groups and support cooperation, information exchange and cultural transmission.

The model should allow kinship, friendship/affiliation, cooperation, exchange, co-residence and group membership to be separately represented. Their correlations should emerge from specified mechanisms or empirical initial conditions rather than be hard-coded as equivalences.

### 4.3 Group formation and reorganisation

Candidate processes include affiliation, incorporation, departure, fission, merger, aggregation, dispersal, migration and dissolution. These need explicit eligibility, decision or interaction rules, costs, triggers and observable outcomes. Group size alone should not determine cohesion or stability. A minimal initial model could compare kin-dominated groups with a controlled minority of mixed groups, varying both the prevalence of mixed groups and the non-kin share within mixed groups independently. Subsequent experiments could then test how affiliation, partnership, adoption/social parenthood, cooperation, refuge, migration, joining, departure and fission change composition. These are separate hypotheses; none is authorised for implementation by this review.

### 4.4 Ecology, resources and mobility

Resource abundance, predictability, spatial concentration, storability, monopolizability and access costs are distinct ecological properties. Their joint effects may influence mobility, settlement, group size, cooperation, storage, territorial claims and opportunities for control. Abundance must not be used as a proxy for all resource properties.

The environmental foundation is broader than ecology and resource availability alone. V3-SCI-ENV-001 defines a connected environmental system comprising geography/geology and spatial structure; meteorology and weather; climate and palaeoclimate; ecology and biological systems; hydrology; and spatially and temporally distributed resource fields. These domains must be distinguishable in the scientific ontology while allowing explicit causal interactions and feedback. Weather, climate, ecological productivity and resource availability operate at different timescales and must not be collapsed into annual averages or a single abundance measure. The environment is a foundational context for all population and social processes, not a fixed backdrop. Human activities may also modify environmental state. The new paper is a proposed research framework; it approves no environmental data, resolution, parameters or implementation.

### 4.5 Cooperation, exchange, institutions and power

Cooperation can support collective provisioning and risk-sharing while also producing unequal influence or dependence. Exchange, property claims, inheritance, authority, enforcement and institutions may alter the distribution and persistence of resources and decision power. These mechanisms must not be collapsed into a single generic economic or political variable.

### 4.6 Culture, knowledge and technology

Learning, teaching, imitation, innovation and transmission media can change group capabilities and intergenerational continuity. Technologies should not appear on a predetermined historical timetable. Adoption depends on access, learning, materials, costs, ecological fit and social transmission.

### 4.7 Inequality and differentiated outcomes

Measure inequality across distinct dimensions: access, consumption, stocks, productive assets, control, obligations, influence, status, risk exposure and demographic outcomes. Distinguish within-group from between-group distributions and individual from household/group measures. Do not collapse these into a composite score without an explicit scientific rationale.

## 5. Stability, continuity and breakdown are outcomes

The model should not contain an unexplained global population target or a universal stabilising force that makes social stability inevitable.

At minimum, distinguish:

- **Population stability:** persistence or change in population size and age structure.
- **Membership stability:** persistence or turnover of members within a group.
- **Structural continuity:** persistence of a group's identity, rules or organisation despite membership turnover.
- **Relational stability:** persistence and renewal of important relationships and network structure.
- **Organisational stability:** persistence of coordination, roles, collective practices or institutions.
- **Resilience:** response to disturbance, including recovery, adaptation or reorganisation.
- **Breakdown:** loss of identity, organisation or viability under a declared operational definition.

Stability is multidimensional and scale-dependent. A group can retain identity while its membership turns over; a group can maintain population size while changing its organisation; and a social system can remain viable through repeated fission and merger. These outcomes require separate measures and should not be conflated.

Extinction and dissolution are valid outcomes. Where a population or group disappears, statistics whose denominators no longer exist should be reported as undefined/not applicable rather than zero.

## 6. Initial empirical and theoretical evidence

The sources below are a starting set, not a universal template for ancestral societies. Contemporary foraging populations are diverse, historically situated and affected by contact, displacement and wider political-economic conditions. They provide comparative evidence about possible social mechanisms, not direct snapshots of deep prehistory.

| Evidence area | Finding relevant to model design | Caution |
|---|---|---|
| Co-residence and kinship | A comparative study of 32 contemporary foraging societies found flexible dispersal/residence patterns and that most co-residents in sampled residential groups were genetically unrelated. This cautions against treating residential groups as biological families. | Contemporary ethnographic sample; not a direct reconstruction of ancestral populations. |
| Networks and cooperation | Hadza network research found structural features including reciprocity, geographic decay and homophily, with cooperative behaviour associated with network position and social distance as well as kinship/proximity. | Associations in one studied population do not establish a universal causal rule. |
| Flexible group size and composition | Research on Martu and other foragers challenges the assumption that residential or foraging groups are necessarily small, closed communities; group size and composition can vary with ecology and wider networks. | Specific ecological and historical context matters; do not universalise one case. |
| Ecological defensibility and inequality | A theoretical synthesis links variation in social organisation to resource defensibility, production skills, complementarity, cooperation and economies of scale. | Framework and explanatory proposal, not a single settled causal model. |
| Wealth transmission | Cross-population research finds wealth includes embodied, material and relational forms; transmission and inequality vary by wealth type and social/ecological setting. | Sample populations and wealth measures are heterogeneous; do not reduce wealth to material possessions or infer a single universal inequality level. |
| Persistent inequality | A recent review argues that enduring wealth inequality is historically contingent and connected to combinations of technology, wealth persistence and concentrated political power, rather than a simple inevitable consequence of agriculture. | A synthesis of archaeological evidence and interpretation; competing explanations and regional variation remain important. |
| Cultural transmission | Theoretical work on cumulative culture highlights the importance of imitation and teaching, with transmission fidelity and learning costs affecting cumulative complexity. | This does not imply a single universal sequence of transmission media or technologies. |

### Selected references

1. Hill, K. R. et al. (2011). “Co-residence patterns in hunter-gatherer societies show unique human social structure.” *Science*, 331(6022), 1286–1289. [https://doi.org/10.1126/science.1199071](https://doi.org/10.1126/science.1199071)
2. Apicella, C. L. et al. (2012). “Social networks and cooperation in hunter-gatherers.” *Nature*, 481, 497–501. [https://doi.org/10.1038/nature10736](https://doi.org/10.1038/nature10736)
3. Bird, D. W., Bliege Bird, R., Codding, B. F. & Zeanah, D. W. (2019). “Variability in the organization and size of hunter-gatherer groups: Foragers do not live in small-scale societies.” *Journal of Human Evolution*, 131, 96–108. [https://doi.org/10.1016/j.jhevol.2019.03.005](https://doi.org/10.1016/j.jhevol.2019.03.005)
4. Kaplan, H. et al. (2009). “The evolutionary and ecological roots of human social organization.” *Philosophical Transactions of the Royal Society B*, 364, 3289–3299. [https://doi.org/10.1098/rstb.2009.0115](https://doi.org/10.1098/rstb.2009.0115)
5. Smith, E. A. et al. (2010). “Wealth transmission and inequality among hunter-gatherers.” *Current Anthropology*, 51(1), 19–34. [https://doi.org/10.1086/648530](https://doi.org/10.1086/648530)
6. Bowles, S. & Fochesato, M. (2024). “The Origins of Enduring Economic Inequality.” *Journal of Economic Literature*, 62(4), 1475–1537. [https://doi.org/10.1257/jel.20241718](https://doi.org/10.1257/jel.20241718)
7. Thornton, A. & Raihani, N. (2014). “Cumulative cultural evolution: The role of teaching.” *Journal of Theoretical Biology*, 347, 74–83. [https://doi.org/10.1016/j.jtbi.2014.01.006](https://doi.org/10.1016/j.jtbi.2014.01.006)

## 7. Implications for the current V3 specification proposal

The existing V3-SCI-SPEC-001 proposal is a useful architecture and governance scaffold, but its opening purpose currently foregrounds inequality more strongly than the project's established research direction. Before it becomes an approved scientific specification, it should be revised so that:

1. social organisation and its emergence, persistence, transformation and breakdown are the primary explanatory target;
2. inequality is one important outcome family within that broader target;
3. group identity, membership continuity, fission, merger and dissolution are explicit scientific concepts;
4. kinship, social affiliation, household, camp, party and group membership remain distinct;
5. demographic and reproductive processes are connected to group formation without presuming a particular reproductive or gender system;
6. stability and resilience are measured at multiple levels and are not imposed by a global regulator;
7. the B9 experimental programme includes social-organisation outcomes as well as inequality outcomes;
8. evidence provenance distinguishes empirical observations, theoretical propositions, model assumptions and experimental findings.

The existing requirements for multidimensional resource properties, multifactorial interaction testing, API-01 contracts, event/history provenance, scheduler alternatives and checkpoint continuity remain important and should be retained.

### 4.8 Foundational environmental systems

The environmental domain is elevated to a foundational research priority. Its detailed scope, interacting domains, temporal and spatial scales, evidence requirements, uncertainty handling, candidate factors and implementation boundary are defined in [V3-SCI-ENV-001](V3_FOUNDATIONAL_ENVIRONMENTAL_AND_GEOGRAPHICAL_SYSTEMS_001.md). This expands the prior ecology/resource treatment and does not authorise implementation.

## 8. Candidate hypotheses and experimental factor structure

The following are research hypotheses to compare, not directional assumptions or approved mechanisms. Each should be framed so that competing explanations can be distinguished.

| Hypothesis ID | Research proposition | Competing possibilities | Candidate outcomes |
|---|---|---|---|
| H-SOC-01 | Initial kin composition influences group formation and persistence | Kin density may support trust/provisioning, constrain network reach, or have effects that depend on ecological and demographic conditions | Group duration, fission/merger/dissolution, membership turnover, cooperation and network reach |
| H-SOC-02 | Incorporation of non-relatives changes group resilience and social-network structure | Non-kin ties may broaden cooperation and information exchange, increase coordination costs, or have context-dependent effects | Group persistence, network connectivity, support flows, conflict and recovery after shocks |
| H-SOC-03 | Group identity can persist despite substantial membership turnover | Continuity may depend more on shared practices, rules, relationships or collective memory than on stable membership; alternative identity criteria may yield different results | Structural continuity, membership turnover, identity loss/reconstitution and intergenerational transmission |
| H-DEM-01 | Reproductive, partnership and caregiving arrangements influence group emergence and continuity | Effects may operate through child survival, labour/provisioning, kin-network growth, residence and group affiliation; no single reproductive strategy is presumed | Birth/death flows, dependent-care load, kin-network structure, group composition and persistence |
| H-ECO-01 | Ecological and resource properties jointly shape mobility, aggregation and group organisation | Abundance alone may be insufficient; predictability, concentration, defensibility and mobility may interact non-linearly | Residential mobility, group size/composition, fission/merger, resource access and inequality |
| H-ORG-01 | Cooperation and collective organisation can both stabilise groups and create internal differentiation | Cooperation may distribute risk and resources, while roles, influence and control may become unequal; effects may vary by scale | Group persistence, participation, influence, resource flows, within-/between-group inequality |
| H-INS-01 | Institutional rules and enforcement can change the persistence of resource/control differences | Rules may constrain accumulation, legitimise it, redistribute resources or fail to be enforced | Control concentration, claims, compliance, conflict, intergenerational persistence and group stability |

### 8.1 Candidate B9 factors

Subject to owner approval of the relevant mechanisms, a first multifactorial screening design should consider these factor families:

- **Initial composition:** prevalence of mixed groups; non-relative share within mixed groups. Treat these as independent factors.
- **Kinship and demography:** kin-network structure, birth/mortality regime, partnership and caregiving assumptions, migration. Reproductive strategy is a research dimension only until separately specified and approved.
- **Ecology/resources:** abundance/productivity, predictability/variance, spatial heterogeneity/concentration, monopolizability/excludability, storability/perishability, mobility/access cost, regeneration/depletion.
- **Social structure:** group size/composition, network connectivity, interaction frequency, overlapping affiliation, coordination costs.
- **Organisation:** provisioning/cooperation rules, fission/merger conditions, collective decision processes and any approved institutional enforcement.
- **Disturbance:** environmental shocks, disease and conflict only as separately approved experimental modules.

The primary ecological interactions should include abundance × predictability, abundance × concentration, concentration × monopolizability, monopolizability × mobility/access cost, and resource predictability × storage. Group-composition factors should be tested for interactions with network connectivity, mobility and ecological conditions. The exact design resolution, factor ranges, contrasts and replication counts remain open pending mechanism definitions and evidence review.

### 8.2 Candidate primary outcome families

Pre-register multiple outcomes rather than a single composite index:

- group formation, persistence/duration, fission, merger, dissolution and reconstitution;
- group identity/structural continuity and membership turnover;
- group size and composition, kin density and non-kin integration;
- network reach, connectivity, relationship persistence and inter-group interaction;
- residential mobility and spatial distribution;
- demographic survival, reproduction, caregiving and population change;
- resource access, consumption, storage, control, influence and multidimensional inequality;
- response to disturbance, including persistence, recovery, adaptation, reorganisation or extinction.

No hypothesis above establishes a causal direction. Effects may be nonlinear, conditional, scale-dependent or absent. A null result is scientifically informative.

## 9. Recommended scientific scoping sequence

This is a proposed order for resolving the science, not implementation authorisation.

1. **Research target and outcome definitions:** settle the explanatory target and operational definitions of group emergence, persistence, fission, merger, dissolution and stability.
2. **Entity ontology and identity:** settle individual, kinship, group, household, camp, party, network and location semantics, including identity continuity.
3. **Demographic and reproductive foundations:** specify birth, maturation, mortality, caregiving, partnership and migration questions; keep reproductive strategies as competing hypotheses until evidence and decisions justify a mechanism.
4. **Minimal group and kinship foundations:** define group identity and membership; specify genealogical kinship separately; operationalise the two initial mixed-group composition factors as experimental inputs only after approval.
5. **Group and network mechanisms:** specify affiliation, membership, cooperation, relationship formation, group growth and reorganisation.
6. **Ecology and spatial context:** specify resource fields, mobility, predictability, concentration, access, storage and defensibility.
7. **Outcome and measurement framework:** define social stability, network persistence, demographic outcomes and multidimensional inequality measures.
8. **Additional mechanisms:** scope exchange, property, institutions, culture, technology, disease and warfare as separately justified modules.
9. **Experimental design:** operationalise B9 factorial/fractional-factorial screening and interaction analysis with preregistered outcomes, contrasts and uncertainty.
10. **Evidence and parameter catalogue:** attach source quality, context, ranges, uncertainty and calibration role to each parameter before numerical values are approved.
11. **Implementation readiness:** approve a minimal mechanism set, deferred modules, invariants, module contracts and acceptance tests before a scientific provider is built.

## 10. Questions to resolve before implementation

- What operational criteria establish a social group's identity, and what events preserve or end that identity?
- Are groups initially treated as cooperative affiliations, kin-based collectives, or a mixture whose composition is experimentally varied?
- Which relationships are required to form or maintain a group, and which are merely correlated with membership?
- How are membership, residence, provisioning and task participation represented when they do not coincide?
- Which demographic and reproductive processes are essential to the first model, and which remain experimental extensions?
- What are the candidate mechanisms for group fission, merger, migration and dissolution?
- Which measures distinguish group persistence from membership turnover and population stability?
- What ecological/resource properties jointly affect mobility, cooperation, settlement and defensibility?
- Which inequality dimensions are primary outcomes, and which are secondary diagnostics?
- What empirical datasets are suitable for calibration, validation or only qualitative comparison?

## 11. Decision boundary

This review is **PROPOSED**. It does not approve any mechanism, parameter, demographic category, group-identity rule, causal relationship, technology sequence or implementation scope.

It recommends revising V3-SCI-SPEC-001 before owner decisions SCI-01 through SCI-14 are requested. Any eventual approval must be recorded in V3-DEC-REG-001 with its exact scope and provenance. Until then, the canonical scientific provider remains blocked. V2.0.4 remains frozen and is not a substitute scientific model.



## 12. Physical landscape and hydrology research review

The foundational environmental programme now has a dedicated first detailed review: [V3-SCI-GEO-001 — Geography, Geology, Terrain and Hydrology Review 001](V3_GEOGRAPHY_GEOLOGY_TERRAIN_HYDROLOGY_REVIEW_001.md). It treats landscape structure and water systems as connected, dynamic and time-dependent, and highlights palaeogeographic reconstruction, spatial connectivity, movement costs, surface water, groundwater and uncertainty as core research issues. The review does not approve a spatial representation, resolution, dataset, parameter or implementation.


## 13. Environmental hazards and extreme events

V3-SCI-HAZ-001 adds infrequent but consequential environmental hazards as a required scientific capability. It covers geological, hydrological/oceanographic, meteorological/climatological and ecological/environmental hazard families, with explicit attention to tsunamis, typhoons, floods and volcanic eruptions. It distinguishes event occurrence and physical propagation from exposure, vulnerability, capacity, impact, response and recovery, and includes compound and cascading hazards. No event model, frequency, parameter or implementation is approved.
