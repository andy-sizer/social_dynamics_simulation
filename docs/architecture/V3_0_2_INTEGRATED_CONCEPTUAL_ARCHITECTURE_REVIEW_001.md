# V3.0.2 Integrated Conceptual Architecture Review — Five-Phase Synthesis

**Document ID:** V3-ARCH-CONCEPTUAL-REVIEW-001  
**Date:** 23 December 2026  
**Status:** Research synthesis / candidate conceptual framework. Not an approved architecture or implementation specification.

## Purpose and boundary

This document integrates the five requested phases following the 19 social-evolution research examinations: (1) candidate entities and relationships; (2) processes and conditions; (3) state changes and cross-level feedback; (4) temporal organisation; and (5) emergence versus externally specified or uncertain features.

It is intended to make the conceptual space coherent enough for subsequent deliberation. It does not approve a final ontology, software class hierarchy, mechanism, scheduler, parameter set, causal claim, or implementation. Candidate concepts are not commitments to model every topic. The existing V3-ARCH-TIME-001 requirement remains in force: organisational levels and temporal processes must be kept conceptually distinct, and fixed-step, event-driven and hybrid approaches must be compared before scheduler selection.

## Phase 1 — Candidate entities and relationships

The first distinction is between things that may have state, connections between things, processes that change them, and conditions under which changes occur. A candidate conceptual inventory follows.

| Candidate | Meaning | Distinctions to preserve |
|---|---|---|
| Individual | A person with a life course, attributes, capabilities and relationships | Individual location, household membership, group membership and population inclusion are separate concepts |
| Household | A potentially changing arrangement of residence, resources, care and domestic coordination | Not automatically a kinship group, group or fixed co-resident set |
| Relationship | A connection between individuals or social units | Kinship, care, trust, obligation, exchange, authority, conflict and communication may differ and may be asymmetric |
| Group | A recognised or organised collective with potentially changing boundaries | Existence, membership, organisation, identity, participation, access and influence are distinct |
| Population | A set of individuals defined for a particular analytical purpose | Not necessarily cohesive, bounded socially, or organised |
| Place / spatial context | Locations and spatial relations, including camps, settlements, territories and environmental features | Individual.location_id, Household.location_id and Camp.location_id must remain distinct; a location is not a social group |
| Resource | A material or ecological item, flow, stock or opportunity | Availability, access, use, possession, ownership, control and dependency are not equivalent |
| Knowledge / practice / artefact | Skills, information, practices, technologies, symbols and material objects | Exposure, understanding, capability, use, transmission and control are distinct |
| Rule / institution | An arrangement shaping expectations, obligations, rights, authority or sanctions | Stated rules, recognised rules, actual practice and enforcement may diverge |
| Organisation / role | An arrangement for coordination, authority or task allocation | Leadership, office, expertise, prestige and coercive power are not interchangeable |
| Event / shock | A bounded occurrence or change, such as migration, dispute, epidemic or disaster | Event occurrence, exposure, interpretation, response and aftermath are distinct |
| Environmental / social condition | A state or context such as predictability, scarcity, risk, connectivity or inequality | A condition is not itself the mechanism through which actors respond |

These categories are analytical candidates, not a proposed class hierarchy. Some may be entities, some state variables, some relationship types, some derived aggregates and some process definitions. The correct representation depends on what causal and temporal work the concept must perform.

### Relationship principles

- A relationship need not imply membership, shared residence, kinship or cooperation.
- Relationships may be directed, reciprocal, asymmetric, multiplex, temporary, persistent, contested or changing.
- Membership does not by itself establish participation, access, obligation, influence or identification.
- A household, group, population and settlement are not interchangeable containers.
- A group may overlap with other groups; exclusivity, nesting and internal homogeneity must not be assumed.
- Socially recognised kinship is distinct from biological descent; caregiving and inheritance need not follow the same connections.
- Access, possession, ownership and effective control over resources must be represented distinctly if they have different consequences.

## Phase 2 — Candidate processes and conditions

The examined processes can be grouped for analytical convenience, without implying separate software modules or a mandatory sequence.

1. **Population and life-course:** birth, death, ageing, reproduction, caregiving, migration and changes in household composition.
2. **Interaction:** communication, observation, learning, teaching, cooperation, competition, bargaining, conflict and dispute resolution.
3. **Material and economic:** production, subsistence, resource access, storage, consumption, exchange, debt, infrastructure construction and maintenance.
4. **Collective and organisational:** association, recruitment, membership change, coordination, collective action, leadership, alliance, splitting, merging and dissolution.
5. **Cultural and institutional:** transmission, innovation, adoption, adaptation, norm formation, institutionalisation, recognition, enforcement, contestation and loss.
6. **Environmental and disruptive:** seasonal variation, ecological change, resource shocks, disease, disasters, violence and spatial transformation.

This grouping is not exhaustive and should not force every observed change into one family. A single process can cross several families. Migration, for example, may change population distribution, household composition, relationships, resource pressure, knowledge transmission, group membership and political arrangements.

### Conditions must not be confused with mechanisms

Potential conditions include resource abundance and predictability; resource heterogeneity, concentration and monopolizability; mobility and connectivity; environmental harshness; exposure and vulnerability; demographic composition; network structure; technological capability; and existing rules or power relations.

A condition describes circumstances. A mechanism describes how a change occurs. Scarcity does not itself cause cooperation, conflict or hierarchy. Shared danger does not guarantee collective action. Contact does not guarantee cultural adoption. A rule does not guarantee compliance. The same condition may produce different outcomes depending on relationships, institutions, alternatives, power and prior history.

### Processes need explicit boundaries

Where relevant, distinguish:
- initiation, trigger, process, completion and aftermath;
- exposure, perception, interpretation and response;
- contact, communication, understanding, adoption, use and onward transmission;
- group existence, membership, organisation and identity;
- agreement, compliance, legitimacy and enforcement;
- formal entitlement and effective control;
- observed pattern and inferred causal process.

## Phase 3 — State changes and cross-level feedback

The conceptual model needs to represent change without presuming that all change occurs at one organisational level. Candidate analytical levels include individual, relationship, household, group, population, settlement/spatial system and wider regional or intergroup system. These levels are not necessarily a strict hierarchy: relationships can connect across households and groups, groups can overlap, and a population can be an analytical aggregation rather than an acting collective.

### State-change chain

A useful generic analytical sequence is:

**conditions and prior state → exposure / opportunity → interaction or process → immediate state change → aggregation and/or emergent pattern → feedback → subsequent state change**

This is a diagnostic scaffold, not a universal causal sequence. Processes may skip stages, repeat, occur concurrently, reverse, or be interrupted. The same process can affect multiple levels directly.

### Upward effects, downward effects and lateral effects

- **Upward effects:** individual actions and relationships contribute to group arrangements; household changes alter population composition; repeated local practices may contribute to wider conventions.
- **Downward effects:** group rules, resource arrangements or authority structures alter individual opportunities, obligations and incentives; population conditions affect household and individual circumstances.
- **Lateral effects:** groups, households or individuals affect one another through exchange, alliance, competition, migration, imitation or conflict.
- **Cross-level feedback:** a higher-level arrangement changes lower-level behaviour, which then reproduces, modifies or undermines that arrangement.

Illustrative loops:

1. Individual contributions support a collective arrangement; the arrangement changes individual access, obligations and incentives; those changed circumstances affect subsequent contributions.
2. Group movement or splitting changes population distribution and connectivity; the new distribution changes future association and resource opportunities; those changes affect later group trajectories.
3. A population shock changes household composition and specialist availability; those changes affect care, production and institutional continuity; the resulting conditions alter later survival, migration and population composition.
4. A rule allocates access; differential access changes resource control and bargaining power; changes in power affect the rule's enforcement, legitimacy or revision.

These examples do not assert that any particular mechanism is already established or should be implemented.

### Aggregation is not emergence

**Aggregation** calculates a higher-level quantity from lower-level states: for example, population totals, average household size, group resource totals or participation rates.

**Emergence** concerns a pattern or property produced through interactions that may acquire causal consequences of its own: for example, a persistent convention, a membership boundary, an alliance or an authority arrangement.

A diagnostic question is whether changing or removing the higher-level property, while holding relevant lower-level attributes fixed, could change subsequent behaviour or outcomes. If yes, the property may be causally consequential rather than merely descriptive. This is a practical diagnostic, not a universal formal definition of emergence.

A model must not silently treat a derived aggregate as an actor with agency. Conversely, if a group-level arrangement has causal effects, it cannot be represented only as a passive summary statistic. The distinction requires explicit design.

### Causal and computational ordering

Mutually dependent levels create an ordering problem. If group properties are derived from individual states, but individuals respond to group properties, the model must specify when each is calculated and when it becomes effective. Simultaneous updates without defined semantics can create circularity or hidden order dependence.

Future design should identify, for each proposed relationship:
- source and target levels;
- whether the link is causal, descriptive, constitutive or observational;
- whether it is direct or mediated;
- direction, delay and possible reciprocity;
- whether it changes state or only a derived measure;
- when the effect becomes visible to other processes;
- whether it is deterministic, stochastic, conditional or unresolved.

No general update algorithm is selected here.

## Phase 4 — Temporal organisation

Organisational level does not determine timescale. Individuals may experience rapid interactions and slow life-course changes; groups may have rapid coordination processes and long-lived membership arrangements; populations may change gradually but experience abrupt shocks. Each level may contain multiple processes with different temporal structures.

### Three distinct notions of time

1. **Process time:** the duration, frequency, pace or temporal logic of the real or hypothesised process.
2. **Scheduler time:** the computational mechanism by which the model advances and orders updates.
3. **Observation time:** when outputs, measurements or snapshots are recorded.

These must not be conflated. A model can use a fixed scheduler while representing processes with different durations. An event-driven scheduler does not make the underlying social process instantaneous. Observation intervals must not accidentally determine causal behaviour.

### Candidate temporal patterns

- Continuous or gradual change.
- Repeated or periodic processes.
- Fixed-duration processes.
- Threshold-triggered changes.
- Discrete events with known times.
- Events with uncertain or interval-valued timing.
- Delayed effects and cumulative exposure.
- Concurrent or overlapping processes.
- Reciprocal processes whose effects unfold together.
- Rare shocks and cascading consequences.
- Long-lived states interrupted by short episodes.
- Irregular processes whose timing depends on state.

These patterns can coexist within one entity, relationship or organisational level.

### Temporal semantics that future design must address

- What constitutes a model tick or unit of simulated time?
- Are event times exact, approximate, interval-valued or unknown?
- How are equal-time events and equal-priority events handled?
- When do changes become visible to other processes?
- Can a process be interrupted, cancelled, delayed, resumed or repeated?
- How are zero-duration transitions and event chains handled?
- How are stochastic draws assigned and reproduced?
- How does observation avoid changing the model's behaviour?
- How are split runs kept equivalent to uninterrupted runs?
- How are cross-level updates ordered when processes overlap?

The scheduler experiment's S10 and S14 tests remain correctness tests: S10 addresses equal-time/equal-priority tie-breaking within the tested semantics; S14 addresses split-run continuity within each scheduler. Neither defines a universal scientific interaction-resolution rule or checkpoint migration between schedulers.

### Scheduler implications

Fixed-step, event-driven and hybrid scheduling remain candidates. No one approach is selected by this conceptual review. Event-driven scheduling is not automatically faster, and hybrid scheduling is not automatically more faithful. Comparisons require equivalent process semantics, comparable outputs and transparent treatment of ordering, concurrency, cancellation, delays, reproducibility and observation.

The existing V3-ARCH-TIME-001 requirement remains the approved architectural requirement; this document does not supersede it.

## Phase 5 — Emergent, externally specified and uncertain features

A useful conceptual framework should classify the status of each proposed feature rather than treating everything as an explicit input or assuming everything should emerge.

### A. Externally specified inputs and initial conditions

Examples may include initial population composition, initial locations, resource distributions, environmental histories, initial relationships, scenario shocks, or an externally imposed rule set. These are scenario choices or empirical inputs, not necessarily endogenous model mechanisms.

An externally specified institution or boundary should be labelled as such. Its presence in a scenario must not be mistaken for an explanation of how it originated.

### B. Endogenous mechanisms and outcomes

These are processes the model may eventually represent as operating within the simulation. Candidate examples include learning, exchange, relationship formation, collective action, group boundary change, institutional adaptation, inequality reproduction or challenge, and population responses.

They are not approved for implementation by being listed here. Each would require a defensible mechanism, scope, evidence basis, assumptions, measurable implications and validation strategy.

### C. Emergent properties

Potential emergent properties include persistent conventions, group organisation, network structure, stratification, authority arrangements, alliances, institutional persistence and spatial concentration. Whether any particular property genuinely emerges depends on the mechanisms and state representation. It must not be hard-coded as an output label and then described as an emergent result.

### D. Derived or descriptive outputs

Examples include population totals, group-size distributions, resource concentration measures, network statistics, inequality indices, migration rates and observed duration of arrangements. Such outputs may describe or measure a pattern without causing it. If a derived measure is later used to influence behaviour, that causal role must be made explicit.

### E. Uncertain, contested or unresolved features

Examples include the origins and interpretation of archaeological indicators; the social meaning of material similarities; the causal importance of particular kinship or reproductive arrangements; how authority becomes legitimate; the conditions under which cooperation or hierarchy emerges; and whether a pattern reflects independent invention, transmission, migration or convergence.

Uncertainty is not a defect to hide. It should be represented in evidence status, alternative explanations, parameter ranges, scenario assumptions or explicit exclusions, as appropriate. The model should not convert an unresolved historical inference into a certain mechanism.

### Classification test

For every proposed feature, ask:

1. Is it an input, an initial condition, a process, a state, a relationship, an event, a derived measure or an emergent property?
2. Is it observed, inferred, hypothesised, assumed for an experiment or invented as a test condition?
3. Does it have causal effects, or is it descriptive only?
4. At what organisational level does it operate, and which other levels can affect it?
5. What is its temporal structure?
6. What evidence, alternatives and uncertainty apply?
7. What would count as a successful test, and what result would challenge the proposed explanation?

## Integrated provisional conceptual map

The following is a conceptual relationship map, not a software architecture:

```text
ENVIRONMENT / SPATIAL CONTEXT / EXTERNALLY SPECIFIED SCENARIO
                         |
                         v
       CONDITIONS, RESOURCES, RISKS, OPPORTUNITIES
                         |
                         v
 INDIVIDUALS <--> RELATIONSHIPS <--> HOUSEHOLDS
       |                |                 |
       +----------------+-----------------+
                         |
             interaction and processes
                         |
       +-----------------+------------------+
       |                 |                  |
       v                 v                  v
   GROUPS          EXCHANGE / WORK       LEARNING /
   AND ROLES       / MATERIAL FLOWS      TRANSMISSION
       |                 |                  |
       +-----------------+------------------+
                         |
             ORGANISATION / RULES /
             AUTHORITY / INSTITUTIONS
                         |
                         v
        POPULATION AND INTERGROUP PATTERNS
                         |
             feedback across levels
                         |
                         +----> changed opportunities,
                                relationships, rules,
                                resources and behaviour

TIME: each process can have its own duration, frequency, delays,
      concurrency and event structure.

OBSERVATION: measures and records change without silently becoming
             causes of the change being measured.
```

The map deliberately shows feedback and overlap rather than a single ladder of social evolution. It does not imply that every society contains every category, that processes occur in this order, or that all higher-level arrangements emerge from lower-level interaction alone.

## Provisional conclusions

1. The conceptual space is better represented as interacting entities, relationships, processes, conditions and observations than as a single hierarchy of nested social groups.
2. Organisational level and timescale are independent dimensions.
3. Cross-level feedback is central, but its causal and computational ordering must be made explicit.
4. Aggregation, emergence and description must not be conflated.
5. The model should distinguish externally specified conditions, endogenous mechanisms, emergent properties, derived outputs and unresolved hypotheses.
6. No universal path from small-scale or egalitarian arrangements to large-scale hierarchy or state formation is assumed.
7. The research supports an integrated conceptual framework, but not yet a final formal ontology or executable architecture.

## Matters requiring later decisions

The five phases can be completed without deciding these now. Before formal architecture or implementation, the project will need to deliberate:
- which candidate entities and relationships are indispensable to the research questions;
- which organisational levels are actual modelled systems and which are analytical views;
- which processes are in scope for the next release and what evidence supports them;
- how state ownership, aggregation, emergence and feedback are represented;
- which temporal semantics are required and how scheduler prototypes will be judged;
- how uncertainty and evidence status are encoded;
- what validation evidence is sufficient for each mechanism and emergent claim.

These are genuine future design decisions, not blockers to this research synthesis.

## Governance status

This is a research synthesis and proposed conceptual framework only. It does not approve implementation of reproductive or gender mechanisms, kinship or inheritance rules, group formation or lifecycle mechanisms, power or inequality mechanisms, political institutions, trade, warfare, disease, settlement or any other social process. It does not choose a scheduler, define performance criteria, merge scheduler prototype PRs, or authorise a release. Existing approved requirements remain unchanged unless separately amended through the project decision process.


## Additional cross-cutting user requirement — logging and event observability — 23 December 2026

The user has introduced a requirement that users can inspect all significant simulation events or a selected subset; every significant event must be loggable, with recording conditional/configurable; and disabled logging must have minimal performance impact. This requirement is cross-cutting and affects event definitions, state-transition boundaries, scheduler/time semantics, entity references, reproducibility, performance and user-facing outputs.

**Provisional requirement ID:** V3-REQ-LOG-001.

**Detailed proposal:** `docs/architecture/V3_0_2_LOGGING_OBSERVABILITY_REQUIREMENT_PROPOSAL_001.md`.

**Public explanation:** `docs/public/V3_0_2_LOGGING_REQUIREMENT_EXPLAINED.md`.

The proposed direction is a central logging/observability interface, a documented catalogue of significant event types, configurable event selection, structured records, and a low-cost disabled fast path that avoids payload construction, formatting, serialisation, locks/queues and I/O where possible. Logging must not alter model outcomes, event semantics or random-number behaviour. Performance must be benchmarked in disabled, selective and all-enabled configurations. Exact event catalogue, filters, output formats, buffering, UI and quantitative overhead target remain open.

**Status:** user requirement received and recorded; formal acceptance criteria and implementation design remain to be completed. This is not approval to implement a particular logging technology or architecture.


## 16.31 Cross-cutting logging and event observability — 23 December 2026

The user's logging requirement is treated as a cross-cutting architectural concern. Every model-defined significant event must be identifiable and capable of being recorded; users must be able to select all significant event types or a subset; and disabled recording must have minimal performance impact.

Logging connects to process/event definitions, state transitions, entity identity, simulation time, scheduler ordering, causal interpretation, reproducibility, performance, testing and user-facing output. It must remain observational: recording configuration must not change event occurrence, model state, substantive ordering or stochastic outcomes. Simulation-world events must remain distinguishable from software diagnostics and performance telemetry.

A candidate central recording interface and maintained event catalogue are proposed. The catalogue should define stable event identities and semantics; it must not imply that unimplemented mechanisms exist. The disabled path should check enablement before expensive payload construction or output work. A benchmark should compare baseline, all-disabled, selective and all-enabled modes using identical deterministic scenarios.

**Technical proposal and acceptance framework:** `docs/architecture/V3_0_2_CROSS_CUTTING_LOGGING_ARCHITECTURE_AND_ACCEPTANCE_PROPOSAL_001.md` (V3-ARCH-LOG-001).

**Status:** cross-cutting requirement recorded; LOG-01–LOG-08 and architecture treatment proposed for review. No event catalogue, storage format, buffering strategy, UI, scheduler, numeric overhead threshold or implementation is approved. V3-ARCH-TIME-001 remains in force; logging does not select a scheduler.

## 16.32 Logging follow-on design — event catalogue, time, user experience and verification — 23 December 2026

The cross-cutting logging requirement has been developed through four companion proposals:

1. **Event catalogue contract** — `docs/architecture/V3_0_2_EVENT_CATALOGUE_CONTRACT_001.md`. Defines candidate significance tests, stable catalogue-entry fields, provenance distinctions and coverage/change control.
2. **Time and ordering integration** — `docs/architecture/V3_0_2_LOGGING_TIME_AND_ORDERING_INTEGRATION_001.md`. Separates process/simulation time, scheduler execution order, observation/recording time and source/evidence time; distinguishes known precedence, same-time ordered execution, concurrency, unknown order and overlapping processes.
3. **User-facing experience** — `docs/public/V3_0_2_USER_EVENT_LOG_EXPERIENCE_PROPOSAL_001.md`. Proposes explicit all/selected/none recording presets, discoverable filters, event/entity/category views, provenance labels and incomplete-log visibility.
4. **Verification and benchmark plan** — `docs/architecture/V3_0_2_LOGGING_VERIFICATION_AND_BENCHMARK_PLAN_001.md`. Maps requirements to unit, API, property, integration, regression and reproducibility tests, and defines baseline/all-disabled/selective/all-enabled benchmark configurations.

**H0 boundary:** current H0 is an explicit-input data/evidence layer. Its `CoordinationEventInput` records are scenario-supplied coordination-event evidence, not endogenous occurrences generated by H0. The catalogue contract therefore does not claim any endogenous event type is approved by the current H0 implementation.

**Status:** proposed contracts and verification plan recorded for review. No event taxonomy, UI, storage format, buffering policy, scheduler or numeric overhead threshold is approved. No code change is made by these documents.
