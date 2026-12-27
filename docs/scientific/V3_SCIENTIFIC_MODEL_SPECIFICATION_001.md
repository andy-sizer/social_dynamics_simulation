# V3 Scientific Model Specification — Proposal 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCI-SPEC-001  
**Version:** 1.0 (SCI-05 comparative research extended)  
**Status:** PROPOSED — no scientific mechanism or parameter in this document is approved for implementation  
**Branch:** `v3.0.4`  
**Date:** 27 December 2026  
**Authority:** Scientific design proposal; subordinate to explicit owner decisions recorded in V3-DEC-REG-001  
**Scope:** General social-evolution model, not a replay of a predetermined historical period

## 1. Purpose and decision boundary

This document proposes a coherent scientific model architecture for V3.0.4. It converts the accepted project direction into an explicit, reviewable set of model boundaries, state domains, process families, measurement rules, experimental strategy and unresolved decisions.

It is deliberately **not** an implementation specification yet. A proposal marked “candidate” is a design hypothesis for owner review, not a settled scientific fact. No code should implement candidate mechanisms, parameter values, causal assumptions or calibration targets until the relevant decisions are approved and entered in V3-DEC-REG-001.

V1 and V2 remain separate. V2.0.4 is frozen and must not be copied, adapted or treated as the scientific definition of V3. The engineering baseline in V3.0.3 supplies reusable runtime, history, checkpoint and scheduler infrastructure only; it does not determine scientific semantics.

## 2. Scientific purpose and explanatory target

### 2.1 Proposed purpose

The primary explanatory target is the emergence, persistence, transformation and breakdown of social organisation over time. The model should investigate how demographic, relational, ecological, organisational, cultural and institutional processes generate and transform social structures, including how groups form, maintain identity, change membership, grow, divide, merge, migrate, reorganise and disappear. Inequality is a major outcome domain within this broader research programme: the model should examine how differences in access, control, consumption, influence, status, risk and life-course outcomes emerge, persist, diminish or change form.

The model should explain mechanisms and conditional outcomes rather than reproduce a single historical chronology. It should permit alternative initial conditions and environmental regimes, long time horizons, and multiple organisational and temporal scales.

### 2.2 Primary explanatory questions

1. Under what combinations of ecological conditions and resource properties do persistent differences in access, control and outcomes emerge?
2. How do mobility, settlement, storage, population density and demographic structure alter those outcomes?
3. When do cooperation, reciprocity, exchange, collective action and group membership reduce or amplify inequality?
4. Under what conditions can property claims, inheritance, institutions, authority and concentrated control become stable?
5. How do technology, information transmission and network structure change these relationships?
6. Which mechanisms interact, exhibit thresholds, or produce path dependence?
7. Which outcomes are robust across plausible parameter ranges, random seeds, scheduler strategies and model formulations?

These are questions, not claims that any one mechanism necessarily causes a particular social structure or inequality outcome. Stability, persistence, reorganisation and breakdown are outcomes to be explained, not properties imposed by the model.

### 2.3 Scope exclusions

- No assumption that inequality is inevitable, linear, or a universal endpoint.
- No assumption that warfare, epidemic disease, slavery or caste are necessary stages or default causes.
- No preselected “capitalist” or other modern economic endpoint.
- No claim that a simulated pattern is historically validated merely because it resembles an observed outcome.
- No fixed 65,000-year replay or prescribed historical sequence.

## 3. Model architecture and units

### 3.1 Multi-level, multi-timescale design

The accepted requirement is to separate organisational levels from temporal processes. The model should represent interacting levels without forcing them into one universal agent type:

- **Individual:** demographic attributes, capabilities, location, affiliations, relationships, resource access and life-course state.
- **Household:** co-residence and/or cooperative provisioning unit, membership history, pooled resources and care/provisioning arrangements.
- **Camp / settlement:** spatially situated aggregation with local population, shared infrastructure and resource-use context.
- **Party / task group:** temporary or persistent coordination unit for travel, production, exchange, defence or other activities.
- **Network / relationship:** dyadic and higher-order ties with explicit type, directionality where relevant, duration and evidence.
- **Group / institution:** membership, rules, roles, authority, collective decisions, sanctions and resource-control arrangements.
- **Region / environment:** spatially varying resource fields, hazards, ecological productivity and connectivity.

These are distinct entities. In particular, `Individual.location_id`, `Household.location_id` and `Camp.location_id` are separate fields with separate semantics; they must not be conflated. Kinship, social-group membership, household membership, co-residence, party participation and observed interaction must likewise remain separately represented. A relationship may influence membership without being identical to membership.

### 3.1.1 Group identity and membership continuity

The scientific specification must distinguish a group's identity/continuity from its current membership. A group may persist while individuals are born, die, join, leave or move; a similarly sized population may instead experience repeated formation, fission, merger and dissolution. The operational identity rule is unresolved and must not be inferred solely from shared location, common ancestry, a fixed size threshold or a software identifier. Earlier project research direction proposes investigating predominantly kin-based initial groups alongside a smaller proportion of mixed groups. This remains a candidate experimental hypothesis, not an approved universal initial condition. If adopted, prevalence of mixed groups and non-relative share within mixed groups must be separate experimental factors. Candidate observables include group formation and dissolution events, membership episodes and turnover, group size/composition, continuity of collective practices or rules where modelled, and inter-group relationships.

### 3.2 Candidate temporal model

Use chronological simulation time as the common reference, with explicit generation/life-course concepts as complementary measures rather than substitutes for time.

Different processes may operate at different rates:
- continuous or frequently updated environmental/resource processes;
- discrete individual life events (birth, maturation, movement, death);
- household and group membership changes;
- episodic interactions, exchange, conflict and collective decisions;
- slower institutional, cultural and technological change.

The scientific specification must define each process's time basis, scheduling eligibility, ordering constraints and observation semantics. Scheduler choice is an execution strategy, not a scientific cause. The five scheduler prototypes remain supported alternatives; no winner, ranking or benchmark-driven default is implied. Whole-run identity and history must persist through scheduler changes.

### 3.3 Candidate authoritative state domains

The authoritative scientific state should be partitioned into versioned, typed domains:

1. Population and life-course state.
2. Household, camp, party and group membership.
3. Spatial location and movement.
4. Ecology, resources, access and stocks.
5. Production, consumption, storage and losses.
6. Relationships, interactions and network structure.
7. Exchange, transfers, obligations and accounting.
8. Property claims, control, inheritance and institutional rules.
9. Culture, knowledge and transmission.
10. Events, observations, provenance and experiment metadata.

Derived measures must be reproducible from authoritative state and event history where practical. Derived indicators must not silently become causal state variables.

## 4. Demography and life course

### 4.1 Candidate entities and state

Individuals should have stable IDs, birth time, optional death time, life-course stage, household membership history, location, relevant capabilities/needs and explicit status for modelled demographic processes. Age is derived from simulation time and birth time; generation is a separate derived/recorded concept with a declared definition.

### 4.2 Candidate process families

- Birth and reproduction, with explicit eligibility, probability/rate, timing and parentage rules.
- Ageing and life-course transitions.
- Mortality, with background and condition-dependent components only if separately approved.
- Household formation, dissolution and membership change.
- Migration and movement between locations.
- Population mixing and demographic interaction between groups.
- Epidemic disease as an optional experimental mechanism.
- Warfare-related mortality/displacement as an optional experimental mechanism.

Disease and warfare must be modular experimental mechanisms. They must not be assumed to exist in the baseline model or treated as default explanations of inequality. Their effects should be separable from ecological shocks, resource competition, social exclusion and other mechanisms.

### 4.3 Decisions still required

Approve the life-course stages; whether reproduction is individual-, pair-, household- or group-mediated; fertility and mortality functional forms; demographic stochasticity; migration decision rules; and whether disease/warfare are included in the first scientific implementation or deferred as plug-in experiments. Reproductive strategies and their possible effects on group emergence, composition and persistence are research questions, not approved mechanisms. Any future distinction between biological variables and socially defined gender roles requires separate operational definitions and explicit approval.

No numerical fertility, mortality, lifespan, migration or disease parameter is proposed here.

## 5. Foundational environmental and geographical systems

The physical and biological environment is the foundational context within which all population, demographic, social, economic and cultural processes take place. It is not a static backdrop and must not be reduced to a single resource-abundance value. Human populations may also modify environmental conditions, so the scientific model must allow reciprocal feedback.

The environmental ontology must distinguish the following connected domains:

- **Geography, geology and spatial structure:** landforms, elevation, slope, terrain, coastlines, islands, rivers, lakes, watersheds, soils, substrate, barriers, corridors, routes, distance and effective movement cost.
- **Hydrology:** surface water, groundwater, drainage, river flow, wetlands, water storage, seasonal availability and flood/drought dynamics.
- **Meteorology and weather:** short-term temperature, precipitation, humidity, wind, storms, heatwaves, cold spells and other relevant extremes.
- **Climate and palaeoclimate:** seasonal regimes, means, variability, predictability, extremes, multi-decadal change and reconstructed past climate conditions.
- **Ecology and biological systems:** vegetation, animal populations, aquatic systems, habitats, biodiversity, food webs, species movement, fire ecology, soil processes, disease ecology, regeneration and ecological disturbance.
- **Resource fields and systems:** spatially and temporally distributed food, water, fuel, materials, land and other usable resources, with distinct properties for quantity, quality, concentration, accessibility, predictability, regeneration, depletion, storage and substitutability.

These domains are causally connected but operate at different spatial and temporal scales. Weather must not be conflated with climate; climate averages must not conceal seasonal variation or extremes; ecological productivity must not be treated as equivalent to human-usable resource availability. Environmental uncertainty, data provenance, reconstruction limits and scale choices must be explicit.

The detailed proposed ontology, interactions, scale requirements, disturbance concepts, human–environment feedback, candidate experiment factors, diagnostics and open scientific decisions are defined in [V3-SCI-ENV-001](V3_FOUNDATIONAL_ENVIRONMENTAL_AND_GEOGRAPHICAL_SYSTEMS_001.md). That paper establishes a core research priority only; it approves no dataset, resolution, parameter, process mechanism or implementation.

## 6. Geography, ecology and resources

### 5.1 Candidate spatial representation

Use a two-dimensional spatial representation with explicit locations and movement costs. Geography should be capable of representing resource patches, barriers, corridors, distance, local carrying constraints and regional heterogeneity. The resolution and topology (for example, grid, graph or continuous coordinates) remain owner decisions informed by performance and scientific needs.

### 5.2 Resource properties must be independently controllable

Resource abundance must not be used as a proxy for all ecological properties. At minimum, distinguish:

- total abundance / productivity;
- temporal predictability and variance;
- spatial heterogeneity and concentration;
- seasonal or episodic renewal;
- storability and perishability;
- divisibility and transportability;
- monopolizability / excludability;
- substitutability;
- mobility and access cost;
- regeneration and depletion dynamics.

Resource classes may differ across these dimensions. The model must not collapse them into a single “richness” scalar.

### 5.3 Resource accounting

For each resource class and relevant location/time interval, define stocks, inflows, extraction/production, transfers, consumption, spoilage/loss, regeneration and closing stocks. Enforce conservation/accounting identities where appropriate. Distinguish resource existence from access, control, ownership claims and realised consumption.

### 5.4 Decisions still required

Approve spatial topology/resolution, ecological process families, resource classes, regeneration and depletion equations, movement costs, and whether environmental shocks are included in the first implementation. Empirical ranges and sources must be attached to parameter definitions before calibration.

## 7. Households, cooperation and social organisation

### 6.1 Candidate household semantics

Households should be explicit, dynamic entities rather than a synonym for biological family. Membership may change through formation, joining, leaving, splitting, merging, birth, death and migration. The scientific definition must distinguish co-residence, shared provisioning, care and resource pooling; these may overlap but are not automatically identical.

### 6.2 Camps, parties and groups

Camps/settlements represent spatial aggregation; parties represent coordinated activity; groups represent socially meaningful membership or collective organisation. Membership can be overlapping where the mechanism requires it. Each membership relation needs start/end time, role or type, source event and provenance.

### 6.3 Cooperation and collective action

Potential processes include shared production, pooled risk, reciprocal help, collective resource management, coordination costs, free-riding, sanctions and collective resistance. They should be separately parameterised and observable. Do not assume cooperation is always egalitarian or that collective action always succeeds.

### 6.4 Decisions still required

Approve household operational definition, whether overlapping membership is allowed for each entity type, group identity and formation/dissolution rules, cooperation mechanisms, and explicit representation of genealogical kinship separately from social membership. Decide whether the candidate initial composition experiment is included: prevalence of mixed groups and non-relative share within mixed groups must be independent factors. The proposed initial composition is not a default or approved parameter.

## 8. Relationships, interactions and evidence

The five engineering producer ledgers are infrastructure for recording model evidence, not a substitute for the scientific mechanisms:

- `GroupRegistry`
- `RelationshipEpisodeLedger`
- `SocialInteractionEvidence`
- `ObservationEvidenceLedger`
- `AffiliationExperiment`

Every scientific mechanism that changes a relationship, group, interaction, observation or affiliation must define the event it emits, the state transition it represents and the provenance needed to reproduce it. All five producers must bind to the same logical run history before model activity. Their portable state must participate in checkpoint/restore and scheduler switching without loss of run identity or history.

Evidence must distinguish:
- model state (what is currently true in the simulation);
- event records (what changed and when);
- observations (what a measurement process detected);
- inference/derived metrics (what analysis concludes from the records).

An observation process must not be treated as the underlying state itself. Measurement frequency, missingness, detection error and aggregation rules must be explicit when relevant.

## 9. Exchange, accounting and economic organisation

### 8.1 Distinct interaction types

The model should not collapse all transfers into “trade”. Candidate types include:

- sharing and pooled provisioning;
- unilateral gifts and transfers without an expectation of a paired return;
- **paired gifting:** a socially linked exchange in which two parties each give to the other, either in a coordinated pair or over an understood interval, while the transfers remain gifts rather than negotiated purchases or explicitly priced trades;
- other reciprocal transfers and delayed return expectations, including cases that are not a paired gift exchange;
- barter;
- negotiated exchange/trade;
- credit and debt;
- accounting and unit-of-account systems;
- money or other generally accepted exchange media.

Each transfer record should identify parties, items/quantities, time, direction, stated or inferred obligation, valuation rule if any, and whether the transfer changes ownership, possession, access or debt. Paired-gifting records should additionally allow a reciprocal-pair or linked-gift identifier, the direction and timing of each gift, whether the pair was expected or completed, any socially understood return expectation, and the degree of equivalence (if any) without assuming a market price or enforceable debt.

Paired gifting must be analytically distinguished from unilateral gifting, generalized reciprocity, balanced reciprocity and negotiated exchange. A candidate research hypothesis is that paired gifting can, under some social and ecological conditions, provide a pathway toward more explicitly negotiated or standardised exchange. This is a hypothesis to test, not an assumed universal evolutionary sequence or an assertion that paired gifting necessarily becomes trade.

### 8.2 Accounting principles

Maintain explicit ledgers for resource flows, stocks, claims, obligations and settlement. A transfer must not create or destroy physical resources unless a production, transformation or loss process is recorded. Valuation is not equivalent to physical quantity; monetary or abstract value must not be introduced without an approved unit and exchange mechanism.

### 8.3 Decisions still required

Approve which exchange types enter the first implementation, whether valuation is endogenous or exogenous, how obligations are represented and settled, and under what conditions money-like media may emerge. No assumption is made that exchange necessarily evolves through a fixed sequence.

## 10. Property, inheritance, institutions and power

### 9.1 Distinguish concepts

The model must distinguish:
- possession / current use;
- access rights;
- exclusion rights;
- transferable claims;
- collective or individual control;
- recognised ownership/property claims;
- inheritance or succession;
- enforcement and dispute resolution.

These concepts may arise in different combinations. A claim is not equivalent to effective control, and formal rules are not equivalent to compliance.

### 9.2 Candidate institutional processes

Potential mechanisms include norm formation, recognition of claims, rule-making, leadership, authority, enforcement, sanctions, dispute resolution, collective governance and resistance. Each mechanism requires an explicit actor, decision rule, scope, enforcement capability and observable consequence.

Inheritance should be modelled only after the object of inheritance, eligible successors, transfer rules, competing claims and enforcement conditions are specified.

### 9.3 Power and inequality

Do not define inequality solely as wealth. Candidate outcome dimensions include resource access, consumption, stocks, control, obligations, influence, status, risk exposure, decision power and life-course outcomes. Report within- and between-household/group distributions separately.

### 9.4 Decisions still required

Approve the first property/claim types, whether property is individual/household/group/collective, recognition and enforcement rules, inheritance eligibility and transfer rules, institutional emergence mechanisms and power measures.

## 11. Culture, knowledge and transmission media

Potential transmission channels include oral communication, imitation, teaching, writing, painting/visual marks, songs, and knotted or encoded strings. These are alternative or coexisting media, not a predetermined technological ladder.

A transmission mechanism should define:
- information or practice being transmitted;
- sender/receiver eligibility and network reach;
- fidelity, mutation and loss;
- learning effort and retention;
- prestige, authority or coercion effects if any;
- medium-specific capacity, persistence and accessibility.

Technology adoption should be modelled as a decision/learning process with costs, benefits, access and social transmission, not as an automatic time trend.

Decisions remain open on which media and knowledge domains are included in the first scientific release.

## 12. Technology, production and mobility

Candidate technology domains include tools, storage, transport, the wheel, draft animals and food-production systems. Their introduction must be conditional on explicit knowledge, materials, skills, ecological suitability, investment and transmission mechanisms. They must not appear automatically at a historical date.

Production systems should distinguish gathering, hunting, cultivation, herding, processing, storage and other approved activities, with explicit inputs, outputs, labour/time costs, risk and resource effects. Mobility should distinguish individual, household, party and group movement where appropriate.

Decisions remain open on the initial technology set, adoption rules, production modes and whether agriculture/herding are part of the first V3.0.4 implementation or later modules.

## 13. Social organisation, stability and inequality measurement

### 12.1 Social-organisation and stability measures

The model should report social-organisation and stability measures alongside inequality measures. Candidate measures include group formation, fission, merger and dissolution rates; group size and composition; membership turnover; group-identity/structural continuity; relationship and network persistence; residential mobility; and recovery, adaptation or reorganisation following disturbance. Each measure needs a declared unit of analysis, operational definition and time window. Population stability must not be used as a proxy for group or social-system stability.

### 12.2 Inequality measurement domains

The model should report separate distributions for:
- resource access and realised consumption;
- stored stocks and productive assets;
- control/exclusion rights;
- debts and obligations;
- influence and decision participation;
- status/recognition where operationalised;
- exposure to shocks and risk;
- survival, fertility and other demographic outcomes.

### 12.3 Required statistical reporting

For each measure, specify unit of analysis, denominator, population at risk, treatment of zero values, missing observations, household/group aggregation, time window and uncertainty. Report distributions and not only a single scalar (e.g. means alongside quantiles, dispersion and concentration metrics where appropriate).

Explicitly distinguish:
- inequality of outcomes;
- inequality of access/opportunity;
- concentration of control;
- between-group differences;
- within-group differences.

Per-capita measures must state the population denominator and household-equivalence assumptions. Avoid changing denominators silently when population composition changes.

### 12.4 Causal interpretation

A model outcome is a conditional result under specified mechanisms and assumptions, not proof of a universal historical law. Distinguish descriptive association, mechanism-level causal effects within the model, and empirical external validity.

## 14. Experimental design and B9

The accepted B9 direction is a multifactorial factorial/fractional-factorial programme with interaction analysis, not one-factor-at-a-time testing. Primary outcomes must include social-organisation processes and stability/breakdown measures as well as multidimensional inequality; the experiment design must not select inequality as the only response family.

### 13.1 Candidate staged programme

1. **Verification:** invariants, limiting cases, conservation/accounting, deterministic replay, and mechanism-off baselines.
2. **Screening:** identify influential factors across a broad, predeclared design.
3. **Interaction analysis:** estimate two-way and selected higher-order interactions; do not infer independent effects from marginal rankings alone.
4. **Nonlinearity and thresholds:** probe response curvature, discontinuities, tipping points and hysteresis where theoretically plausible.
5. **Integrated scenarios:** combine demographic, ecological, organisational, institutional and technological factors.
6. **Robustness:** vary seeds, parameter ranges, initial conditions, model formulations and scheduler implementations.
7. **External validation:** compare selected model observables with independent empirical evidence and assess where the model fails.

### 13.2 Required joint ecological factors

At minimum, design experiments that vary resource abundance jointly with:
- predictability;
- spatial heterogeneity/concentration;
- monopolizability/excludability;
- mobility/access cost.

Other factors should include storage, demography, group structure, network properties, exchange, institutional enforcement and technology only once those mechanisms are approved.

### 13.3 Candidate group-composition factors

If initial group composition is approved for the first experimental programme, vary independently:
- prevalence of mixed groups among all initially seeded groups;
- non-relative share within mixed groups.

Do not collapse these into a single “kinship” factor. Their effects should be tested in interaction with network connectivity, mobility/access cost and ecological/resource conditions. Subsequent changes in composition through joining, departure, partnership, adoption/social parenthood, migration, fission or merger require separate approved mechanisms and should not be silently bundled into initial conditions.

### 13.4 Primary outcome families

B9 primary outcomes should include group formation and duration, group identity/structural continuity, membership turnover, group size/composition, fission/merger/dissolution, network persistence/connectivity, residential mobility and post-disturbance persistence/recovery/reorganisation. Retain separate demographic and multidimensional inequality outcomes. Do not combine these into a single score without an approved scientific rationale.

### 13.3 Analysis requirements

Pre-register primary outcomes, factor ranges, contrasts, replication counts and analysis rules. Retain raw run-level data, seeds, configurations, model revision, scheduler/segment history and analysis provenance. Avoid a composite “inequality score” unless its construction and scientific rationale are explicitly approved.

## 15. Parameters, configuration and empirical grounding

No numerical parameter values are approved by this proposal.

Every parameter must have:
- stable identifier and name;
- scientific definition and unit;
- owning mechanism/module;
- admissible type, range and constraints;
- default status (required, optional, derived, or disabled);
- empirical or theoretical source and uncertainty range where available;
- sensitivity/experimental role;
- validation rules and compatibility/version policy.

Configuration validation must reject unknown keys, wrong types, invalid ranges, inconsistent combinations and unsupported mechanism settings before a run starts. The configuration schema itself must be versioned and included in run provenance.

Separate:
- empirically grounded parameters;
- theoretically motivated parameters;
- calibration parameters;
- exploratory parameters;
- numerical/engineering settings.

Do not present a calibrated value as independently validated evidence.

## 16. API, modularity and implementation boundary

The accepted API-01 requirement applies: every public module interface requires a contract and tests. Proposed scientific modules are:

1. population/life course;
2. household and social organisation;
3. geography and ecology;
4. resource accounting and subsistence;
5. mobility and settlement;
6. relationships, interactions and groups;
7. exchange and accounting;
8. institutions, property and power;
9. culture, knowledge and technology;
10. measurement, experiments and analysis.

Each module must declare authoritative state, inputs, outputs, emitted events, invariants, time semantics, configuration schema, checkpoint representation and public API contract.

The canonical scientific provider must assemble approved modules and bind all five history producers before any model activity. The existing engineering provider wrapper and codec are enabling infrastructure; they do not authorise a scientific provider until the model specification and parameter catalogue are approved.

## 17. Reproducibility, checkpointing and scheduler equivalence

Every run must retain:
- immutable logical run ID;
- model/specification and configuration versions;
- initial conditions;
- RNG algorithm and complete stream/state provenance;
- scheduler segments and switch events;
- complete append-only event/observation history;
- checkpoint lineage and state-codec versions;
- software revision and experiment identity.

A scheduler switch must not create a new logical run or truncate history. For mechanisms expected to be scheduler-independent, define canonical event/observation traces and test uninterrupted versus switched execution. Where exact equivalence is not scientifically or semantically possible, document the difference and do not claim equivalence.

Checkpoint/restore must preserve authoritative model state, all five producer states, RNG continuity, run identity and exact history prefix. No pickle or opaque runtime object serialization.

## 18. Verification and validation

Separate software verification from scientific validation.

**Verification** includes module contracts, property-based tests, invariants, conservation/accounting, deterministic replay, checkpoint/restore, scheduler-switch continuity, boundary cases and statistical/reproducibility tests.

**Scientific validation** includes empirical comparison, calibration uncertainty, independent data, sensitivity analysis, alternative formulations, face-validity limits and documented failures.

A model can pass all software tests and still be scientifically inadequate. Conversely, resemblance to one empirical case does not excuse broken invariants or non-reproducible results.

## 19. Proposed implementation sequence after approval

1. Approve the scientific purpose, entity/state ontology and measurement framework.
2. Approve a minimal first-release mechanism set and explicit deferred modules.
3. Approve parameter catalogue structure, initial ranges and evidence requirements.
4. Specify module contracts and invariants.
5. Implement a minimal integrated scientific provider with all-five history binding.
6. Add mechanism-specific tests, measurement validation and checkpoint/scheduler continuity.
7. Establish B9 screening and interaction experiments.
8. Calibrate and validate against independent evidence; publish limitations.

No implementation step begins merely because this proposal is written.

## 20. Owner decisions requested

The following decisions are required before scientific implementation. Each is intentionally separated so the owner can approve, reject or amend a bounded scope.

| ID | Decision requested | Proposal status |
|---|---|---|
| SCI-01 | Confirm the general explanatory purpose and non-historical-replay scope in Sections 1–2 | Awaiting owner decision |
| SCI-02 | Confirm multi-level entity ontology, distinct location IDs, and separation of group identity from membership continuity in Section 3 | Awaiting owner decision |
| SCI-03 | Approve the proposed demographic/life-course mechanism families, and decide whether disease/warfare are deferred experimental modules | Awaiting owner decision |
| SCI-04 | Approve the 2D geography direction and independently controlled resource-property dimensions | Awaiting owner decision |
| SCI-05 | Approve household/camp/party/group distinctions, kinship versus social membership, candidate initial group-composition factors, and cooperation/collective-action scope | Awaiting owner decision |
| SCI-06 | Approve the distinction between model state, events, observations and derived measures; require all five producer ledgers to bind before model activity | APPROVED |
| SCI-07 | Decide which exchange/transfer types enter the first scientific implementation, including whether paired gifting is included as a distinct mechanism | Awaiting owner decision |
| SCI-08 | Decide whether property, inheritance and institutional mechanisms enter the first release, and their initial scope | Awaiting owner decision |
| SCI-09 | Decide which culture/transmission media and technology domains enter the first release versus later modules | Awaiting owner decision |
| SCI-10 | Confirm multidimensional inequality measurement and explicit per-capita denominators | Awaiting owner decision |
| SCI-11 | Confirm B9 multifactorial factorial/fractional-factorial design with interaction and threshold analysis | Awaiting owner decision |
| SCI-12 | Approve parameter-catalogue and empirical-grounding requirements; defer all numerical values to a sourced catalogue | Awaiting owner decision |
| SCI-13 | Confirm API-01 module contracts, reproducibility, full-history and checkpoint/scheduler continuity requirements for the scientific model | Awaiting owner decision |
| SCI-14 | Select the minimal first-release mechanism set and explicitly list deferred modules | Awaiting owner decision |

## 21. Approval rule and current disposition

Approval of an individual SCI decision authorises only the scope stated in that decision. It does not automatically approve numerical parameter values, additional mechanisms, implementation details or unrelated decisions.

Until recorded as approved in V3-DEC-REG-001:
- this document remains a proposal;
- scientific mechanisms and parameter values remain unapproved;
- the canonical scientific provider remains unimplemented;
- V2.0.4 remains frozen and is not a substitute;
- V3.0.4 may contain specification, evidence review and contract preparation, but must not silently turn proposed assumptions into executable model behaviour.

**Requested owner action:** review SCI-01 through SCI-14, approve or amend them individually or by clearly stated grouped decisions, and identify the intended minimal first-release scope.


## 22. Scoping review incorporation — 27 December 2026

Version 0.2 incorporates the initial V3-SCI-SCOPE-001 review by placing social organisation and its emergence, persistence, transformation and breakdown at the centre of the explanatory purpose. Inequality remains a major, multidimensional outcome domain rather than the sole research target.

The proposal now explicitly identifies group identity versus membership continuity as a scientific specification problem; separates kinship, social-group membership, household membership, co-residence, party participation and interaction; adds candidate social-organisation measures to the outcome framework; and clarifies that reproductive strategies and any associated biological/social categories remain research questions only. It also records the candidate initial-composition hypothesis (predominantly kin-based groups with a smaller proportion of mixed groups) as two independent experimental factors: prevalence of mixed groups and non-relative share within mixed groups. This is not an approved initial condition or parameter.

This revision remains **PROPOSED**. SCI-01 through SCI-14 remain awaiting owner decision. No mechanism, parameter, reproductive strategy, gender model, group-identity rule or implementation scope is approved by this revision.


## 23. Detailed physical landscape and hydrology review — 27 December 2026

V3-SCI-GEO-001 develops the geography, geology, terrain and hydrology component of the foundational environmental domain. It identifies candidate landscape and water-system characteristics, temporal persistence and change, surface water and groundwater, terrain-dependent movement and connectivity, palaeogeographic reconstruction, uncertainty, candidate hypotheses and representation alternatives.

The detailed review is linked from V3-SCI-ENV-001. It remains proposed scientific research material. No spatial topology, resolution, terrain-cost function, hydrological process model, dataset or implementation is approved.


## 24. Environmental hazards and extreme events — 27 December 2026

V3-SCI-HAZ-001 establishes infrequent but consequential environmental hazards as a required scientific capability. Candidate families include geological/geophysical, hydrological/oceanographic, meteorological/climatological and ecological/environmental hazards. Explicit examples include tsunamis, typhoons/tropical cyclones, floods, volcanic eruptions, earthquakes, landslides, drought and wildfire.

The specification distinguishes hazard occurrence, physical footprint and propagation from exposure, vulnerability, capacity, impacts and recovery. It includes compound and cascading hazards and the possibility of persistent changes to environmental state and social organisation. Event occurrence must not be treated as an annual routine shock; stochastic rates, scenario-driven events and reconstructed sequences are distinct experimental approaches.

The detailed review is linked from V3-SCI-ENV-001 and V3-SCI-GEO-001. This is proposed scientific scope only. No hazard priority, event frequency, magnitude distribution, process solver, vulnerability function, impact rule, recovery mechanism, dataset, parameter or implementation is approved.


## 25. Owner review and paired-gifting amendment — 27 December 2026

The owner endorsed the scientific specification's overall analytical breakdown and general structure as a reasonable reflection of prior project discussions, subject to the addition below. This is approval of the specification framework as a basis for continued decision-making; it is not blanket approval of every candidate mechanism, parameter, first-release inclusion or implementation detail. The bounded SCI-01–SCI-14 decisions remain to be resolved as specified in Section 20.

The owner identified **paired gifting** as a distinct phenomenon missing from the exchange section. Version 0.6 adds it separately from unilateral gifting and other forms of reciprocity. The proposed representation treats paired gifting as linked gifts between parties, with separate records for each direction and optional linkage, timing, expectation and equivalence metadata. It is not collapsed into negotiated trade or priced exchange. The possible role of paired gifting as a precursor or pathway toward trading is recorded as a testable hypothesis only; no universal sequence or causal transition is assumed.

The first-release inclusion of paired gifting remains part of SCI-07 and SCI-14 and requires specific owner decision. No source code or runtime behaviour is authorised by this amendment.


## 26. Owner decision SCI-06 — 27 December 2026

**SCI-06 — APPROVED.** The model must keep model state, events, observations and derived measures conceptually and structurally distinct. All five V3 model-history producer ledgers must be bound to the active run-history recorder before model activity begins. This confirms the existing provider-binding and run-history architecture as a scientific-model requirement. It does not approve additional scientific mechanisms, parameter values or first-release scope.


## 26. SCI-05 owner discussion and literature review — 27 December 2026

The owner clarified that social group types must be capable of both scenario initialisation and recognition as they emerge during a run. Group types should be formally defined analytical units with literature-grounded terminology and explicit properties. The owner also confirmed that individuals may belong to multiple groups simultaneously. The complete taxonomy is intentionally deferred until scientific research is completed.

Added V3-SCI-GROUP-TAX-001, a literature-informed first-pass review. It recommends a multi-axis ontology rather than one flat hierarchy and distinguishes kinship relations/kindreds/descent groups, family/domestic alliances, households, residential aggregations, activity groups, cooperative groups, corporate/institutional groups and wider identity/community formations. It highlights that family and household, kinship and descent, residence and social membership, and residential versus activity groups are not interchangeable. It proposes type-specific initialisation and emergence recognition, dynamic membership, explicit lifecycle histories, and evidence-based recognition criteria.

SCI-05 remains under discussion. This review does not approve a final taxonomy, any first-release group type, emergence algorithm, numerical threshold or implementation. Existing owner agreement to overlapping memberships and dual initialisation/emergence routes is recorded as design direction only.


## 27. Owner decisions SCI-01–SCI-07: discussion status — 27 December 2026

The owner has explicitly approved SCI-01 (scientific purpose), SCI-02 (social entities and identity) and SCI-04 (geography and environment). SCI-06 (evidence/history separation and binding all five producer ledgers before model activity) and SCI-07 (distinct exchange/gifting concepts, including paired gifting) are agreed.

SCI-03 remains deferred. The owner clarified the conceptual separation: (a) occurrence of disease and warfare as event mechanisms, and (b) social responses to disease and warfare as separate mechanisms. This distinction is recorded for the eventual decision; first-release inclusion and detailed mechanisms remain unresolved.

SCI-05 remains under discussion pending research. The owner confirmed that group types should be formally defined analytical units usable both for initial scenario specification and for recognising emergence during a run, and that individuals may belong to multiple groups simultaneously. The final taxonomy is to be settled after scientific research. The first-pass review is V3-SCI-GROUP-TAX-001.

No approval of a complete group taxonomy, specific group-emergence algorithm, numerical threshold, first-release mechanism set or source-code implementation is implied by these discussion outcomes.


## 28. SCI-05 comparative terminology research — 27 December 2026

Added V3-SCI-GROUP-MATRIX-001, a comparative terminology matrix supporting the open SCI-05 decision. The matrix separates relations, networks, categories/affiliations, spatial/activity aggregations and corporate/institutional groups. It compares kinship networks, kindreds, descent affiliations, lineages, clans, families, households, co-residential groups, camps, activity parties, cooperative groups, corporate groups, ritual/age-grade associations and wider identity formations.

The research strengthens the requirement to keep residence, domestic functions, kinship, descent, activity participation, identity and collective organisation analytically distinct. It also records that multiple overlapping memberships are a general design requirement, while a particular descent system may impose exclusivity within its own type-specific membership rule. This qualification does not alter the owner's approval of simultaneous membership in multiple different groups.

SCI-05 remains under research and owner discussion. The layered ontology is a research recommendation, not yet an approved taxonomy, API schema, first-release type set, emergence algorithm or implementation authorisation.
