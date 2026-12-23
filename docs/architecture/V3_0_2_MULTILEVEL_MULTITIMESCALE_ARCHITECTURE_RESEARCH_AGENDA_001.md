# V3.0.2 — Multi-Level, Multi-Timescale Architecture Research Agenda

**Document ID:** V3-ARCH-RESEARCH-001  
**Requirement:** V3-ARCH-TIME-001  
**Status:** Approved architectural requirement; research and detailed design pending  
**Date:** 22 December 2026  
**Target:** V3.0.2  
**Format:** Markdown

## 1. Purpose

This document defines the comparative research and design work required to satisfy the approved multi-level, multi-timescale architecture requirement. It is not a completed architecture specification and does not authorise implementation of substantive social mechanisms.

## 2. Requirement

SDS must represent organisational levels and temporal processes as independent dimensions. Organisational levels may include individuals, relationships, groups, communities, populations and wider social systems. Temporal processes may include interactions, life histories, relationship and group persistence, demographic change, cultural transmission, environmental change and long-run social transformation.

Processes at any organisational level may operate over multiple timescales. The architecture must not assume one timescale per level (for example, daily individuals, annual groups, millennial populations). Process-specific temporal semantics must be explicit.

The architecture must support justified cross-level coupling and explain how events, states, aggregates and observations move between levels and across time. Fixed-step, event-driven and hybrid time advancement must be compared; none is preselected.

## 3. Comparative literature agenda

The first review should cover these eight study families/papers:

1. Mathieu, Morvan and Picault (2018), “Multi-level agent-based simulations: Four design patterns.” Examine explicit organisational levels, aggregation/disaggregation and coupling patterns.
2. Brugière, Nguyen-Ngoc and Drogoul (2022), “Handling multiple levels in agent-based models of complex socio-environmental systems: A comprehensive review.” Extract terminology, model structures, coupling methods and unresolved methodological issues.
3. Sun et al. (2026), “Multi-level agent-based modelling of social-ecological systems: Bridging the gap between the micro and macro levels.” Examine intermediate organisational levels and micro–macro integration.
4. Silverman et al. (2013), “When Demography Met Social Simulation: A Tale of Two Modelling Approaches.” Examine integration of demographic statistics and behavioural agents across individual, household and population levels.
5. Fogarty, Creanza and Feldman (2013), “The role of cultural transmission in human demographic change: an age-structured model.” Examine age structure, vertical/oblique/horizontal transmission and demographic feedback.
6. ArchMatNet and Paleolithic cultural-transmission/local-extinction models. Examine spatial groups, camps, mobility, social networks, innovation, learning, exchange, local extinction and archaeological-scale outputs.
7. Nguyen, Howick and Megiddo (2024), “A framework for conceptualising hybrid system dynamics and agent-based simulation models.” Examine hybrid ABM/system-dynamics coupling and time advancement.
8. Social-protocell and Neolithic expansion simulation examples. Examine reproduction/demography, spatial movement, overlapping generations, cultural identity and generational/annual time treatment.

This is a focused starting set, not a claim of systematic or exhaustive coverage. Add or replace studies when a review identifies a more direct precedent. Record complete bibliographic details and source links in the V3 research reference register.

## 4. Extraction matrix

For each study, record:

- research question, domain and intended explanatory scale;
- entities and organisational levels represented;
- relationships and cross-level coupling mechanisms;
- temporal units, resolution and advancement mechanism;
- event scheduling, update order, simultaneity and event ordering;
- life histories, births/deaths, migration and overlapping generations where present;
- cultural innovation, learning, transmission, retention, adoption, modification and loss;
- environmental dynamics and feedback;
- spatial representation, mobility and network structure;
- aggregation/disaggregation and how macro conditions affect lower-level agents;
- outputs, observables and archaeological proxies;
- uncertainty, calibration, validation and sensitivity methods;
- computational scaling, runtime and performance constraints;
- assumptions, limitations, known artefacts and omitted processes;
- reusable architectural ideas versus domain-specific assumptions unsuitable for SDS.

Separate (a) what a model implements, (b) what its authors infer from results, and (c) what empirical evidence supports. Do not treat a model precedent as proof of a social mechanism.

## 5. Time-advancement comparison

Compare at least:

### Fixed-step

Assess regular updates, process-specific step sizes, synchronisation, event placement within steps, numerical/temporal resolution effects, computational cost and ease of reproducibility. Determine when a fixed step is sufficiently fine and when it creates avoidable cost or artefacts.

### Event-driven

Assess scheduling and processing the next event, event queues, simultaneous events, tie-breaking, causal ordering, cancellation/rescheduling, long periods without events and deterministic replay. Identify processes that cannot safely be represented only as discrete events.

### Hybrid

Assess combining scheduled events with periodic processes (for example, environmental updates, demographic accounting or observation windows). Specify interactions between event queues and regular updates, clock boundaries, ordering rules and reproducibility. Avoid hybrid complexity unless it provides a justified benefit.

For each approach, identify validity conditions, failure modes, temporal aliasing, missed/duplicated events, boundary effects, order dependence, approximation error and performance implications. If multi-rate scheduling or update skipping is proposed, require tests showing that the approximation does not materially change relevant outputs, or quantify the change.

## 6. Architectural questions

1. Which organisational levels are first-class entities, and which are analytical aggregates or views?
2. What explicit links connect individuals, relationships, groups, communities and populations?
3. Which processes act at each level, and which span levels?
4. What are the time unit and resolution of each process, and how are these calibrated or justified?
5. How do events update state at multiple levels without hidden duplication or inconsistent aggregates?
6. How are group and relationship persistence represented across membership turnover, migration, births and deaths?
7. How are overlapping generations and age/life-stage processes represented without imposing a single universal generation interval?
8. How do slower cultural and environmental processes interact with faster social events?
9. What is the causal and computational meaning of synchronisation boundaries?
10. How are stochastic streams, event ordering and checkpoint/restart made reproducible?
11. How are results compared across time resolutions and alternative schedulers?
12. What are the runtime and memory consequences at long horizons and increasing population/network sizes?

## 7. Expected V3.0.2 deliverables

1. Annotated comparative literature matrix and reference register.
2. Organisational-level ontology and cross-level coupling specification.
3. Temporal-process inventory: time units, resolution, event types, update rules, persistence and observation semantics.
4. Comparative assessment of fixed-step, event-driven and hybrid advancement, with recommendation and rationale.
5. Architecture diagrams and module/interface/data-flow specification.
6. Temporal-resolution, scheduler-equivalence, reproducibility, validation and performance test plan.
7. Decision log of unresolved questions and any mechanisms requiring separate approval.

## 8. Scope exclusions

The requirement does not commit SDS to replay a specific historical period or a fixed 65,000-year run. It does not approve any specific starting date, empirical calibration, historical trajectory or evolutionary narrative.

It does not approve births, mortality, migration, reproductive strategies, gender roles, language, trade, warfare, institutions, cultural-learning rules or any other substantive mechanism simply because a precedent model includes them. Each requires separate evidence review, operational definition, design decision and explicit approval. The architecture must remain capable of representing alternatives without embedding a preferred causal account.

## 9. Acceptance criteria for the architectural requirement

The requirement is satisfied at the design level only when:

- organisational levels and temporal processes are explicitly distinguished;
- cross-level links and coupling directions are specified and justified;
- every modelled process has documented temporal semantics;
- the time-advancement strategy is selected from a documented comparison, not convenience alone;
- ordering, synchronisation, simultaneity, persistence and observation rules are explicit;
- reproducibility and temporal-resolution sensitivity are addressed;
- long-horizon performance and validation plans exist;
- unresolved scientific mechanisms remain clearly separated from approved architecture.

Implementation acceptance will require separate API-01 contracts, tests, integration evidence, reproducibility checks and performance benchmarks. Passing architectural review does not establish empirical validity.

## 10. Change history

| Date | Change | Status |
|---|---|---|
| 22 Dec 2026 | Initial issue recording approved V3-ARCH-TIME-001 and the V3.0.2 comparative research agenda. | APPROVED SCOPE; DESIGN PENDING |


## 11. Approved scheduler implementation experiment — V3.0.2

**Decision:** The user has approved five experimental scheduler prototypes, to be implemented and studied in the following order, from the currently assessed easiest to most difficult:

1. **Conventional fixed-step ABM:** global clock and staged/ordered activation; establishes the baseline.
2. **MASON-style event scheduler:** priority queue, one-off and recurring events, cancellation/rescheduling, and explicit deterministic ordering.
3. **SimPy-style process-based discrete-event simulation:** suspended/resumed processes and event/time-out yielding.
4. **Mesa-style hybrid ABM:** recurring model/agent updates combined with irregular scheduled events.
5. **AnyLogic-style engine-level hybrid:** explicit distinction between time-advancing steps and zero-duration event execution, with synchronous/asynchronous or mixed process execution where needed.

This ordering is the approved experimental sequence, not a claim that each prototype will be equally small or that the eventual production design must follow one of these frameworks literally.

### Experimental controls

- Use common scenario definitions, input data, process descriptions and comparable output/reporting interfaces wherever that can be done without forcing the prototypes to share a scheduler implementation.
- Keep each scheduler implementation genuine and independently inspectable; common harness code must not conceal scheduler-specific behaviour.
- Establish and test intended process semantics before interpreting performance measurements.
- Record implementation choices, limitations, anomalies and observed trade-offs as they arise.
- Do not predefine a weighted scorecard, thresholds, winner, or final evaluation criteria in this approval. Collect the evidence first; deliberate on criteria and interpretation after the results are available.
- Preserve the possibility that two complementary implementations may be justified for different process or experimental needs. This is an allowed outcome, not a presumption.

### Required documentation deliverable

Create and maintain a technical report suitable for both project use and an external technical audience. It must describe the five implementation approaches, their actual implementations and assumptions, the shared experimental harness and scenarios, the evaluation process, results, limitations and the reasoning behind the eventual recommendation. The report should distinguish planned methods from completed work and measured results from interpretation. It should be updated throughout the exercise, not reconstructed only at the end.

### Approval boundary

This approval authorises the five scheduler experiments and their supporting harness, tests and documentation within V3.0.2. It does not select a final scheduler, approve a final scorecard or evaluation thresholds, establish that one scheduler is superior, or approve substantive social mechanisms or a particular historical simulation. Any final choice—including adoption of one or two implementations—requires a later evidence-based decision.

**Status:** CONFIRMED WORKSTREAM; implementation and results pending.


### 11.1 Explicit confirmation — 23 December 2026

The user explicitly confirmed the four experimental controls and the public-facing methods and results report. The five-prototype sequence and protocol are therefore fully confirmed as the V3.0.2 workstream. Final evaluation criteria remain intentionally undecided pending results.
