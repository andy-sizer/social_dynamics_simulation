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

For each study, record: research question and domain; entities and organisational levels; relationships and cross-level coupling; temporal units, resolution and advancement mechanism; event scheduling and update order; life histories, births/deaths, migration and overlapping generations; cultural innovation, learning, transmission, retention, adoption, modification and loss; environmental dynamics and feedback; spatial representation, mobility and network structure; aggregation/disaggregation; outputs and observables; uncertainty, calibration, validation and sensitivity methods; computational scaling; assumptions and limitations; reusable architectural ideas versus domain-specific assumptions unsuitable for SDS.

Separate what a model implements, what its authors infer from results, and what empirical evidence supports. Do not treat a model precedent as proof of a social mechanism.

## 5. Time-advancement comparison

Compare fixed-step, event-driven and hybrid approaches. For fixed-step, assess regular updates, process-specific step sizes, synchronisation, within-step event placement, temporal resolution effects, cost and reproducibility. For event-driven, assess event queues, simultaneous events, tie-breaking, causal ordering, cancellation/rescheduling, deterministic replay and processes that cannot safely be represented only as discrete events. For hybrid, assess interactions between scheduled events and periodic processes, clock boundaries, ordering and reproducibility, avoiding unnecessary complexity.

For each approach, identify validity conditions, failure modes, temporal aliasing, missed/duplicated events, boundary effects, order dependence, approximation error and performance. If multi-rate scheduling or update skipping is proposed, require tests showing the approximation does not materially change relevant outputs, or quantify the change.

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

The requirement does not commit SDS to replay a specific historical period or a fixed 65,000-year run. It does not approve any specific starting date, empirical calibration, historical trajectory or evolutionary narrative. It does not approve births, mortality, migration, reproductive strategies, gender roles, language, trade, warfare, institutions, cultural-learning rules or any other substantive mechanism simply because a precedent model includes them. Each requires separate evidence review, operational definition, design decision and explicit approval.

## 9. Acceptance criteria

The design must distinguish organisational levels and temporal processes; specify cross-level links and coupling; document temporal semantics for each process; select time advancement based on a documented comparison; specify ordering, synchronisation, simultaneity, persistence and observation rules; address reproducibility and temporal-resolution sensitivity; provide long-horizon performance and validation plans; and separate unresolved scientific mechanisms from approved architecture. Implementation acceptance additionally requires API-01 contracts, tests, integration evidence, reproducibility checks and performance benchmarks. Passing architectural review does not establish empirical validity.

## 10. Change history

| Date | Change | Status |
|---|---|---|
| 22 Dec 2026 | Initial issue recording approved V3-ARCH-TIME-001 and the V3.0.2 comparative research agenda. | APPROVED SCOPE; DESIGN PENDING |

---

**Archive note (28 December 2026):** This is the preserved ChatGPT Library source version, retained for historical provenance and content comparison. The canonical, expanded GitHub document is `docs/architecture/V3_0_2_MULTILEVEL_MULTITIMESCALE_ARCHITECTURE_RESEARCH_AGENDA_001.md`. Do not treat this snapshot as a separate active specification or overwrite the canonical GitHub document with it.
