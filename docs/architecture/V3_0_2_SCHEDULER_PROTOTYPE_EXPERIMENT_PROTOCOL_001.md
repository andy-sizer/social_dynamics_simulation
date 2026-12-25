# V3.0.2 — Scheduler Prototype Experiment: Methods and Reporting Protocol

**Document ID:** V3-ARCH-SCHED-EXP-001  
**Status:** Approved experimental workstream; prototype implementation pending  
**Date:** 23 December 2026  
**Target:** V3.0.2  
**Format:** Markdown

## 1. Purpose

This document defines the approved experimental programme for implementing and studying five time-advancement approaches for the Social Dynamics Simulation (SDS). It is both a working protocol and the foundation for a technical report suitable for external readers.

The purpose is not to prove that a preferred scheduler is best. It is to create comparable, inspectable implementations, collect evidence about their behaviour and costs, and make a later evidence-based decision. The final outcome may be one implementation or two complementary implementations.

## 2. Approved prototype sequence

The implementation order is from the approaches currently assessed as easiest to the most difficult. This is a practical work sequence, not a ranking of expected quality.

### Prototype 1 — Conventional fixed-step ABM

A global model clock advances in fixed increments. Agents or processes are activated through explicit stages or ordering rules. This establishes a straightforward reference implementation.

### Prototype 2 — MASON-style event scheduler

A discrete-event queue schedules one-off and recurring events. The implementation will make priorities, cancellation/rescheduling, and deterministic ordering explicit. Equal-time events must not depend on incidental container or heap behaviour.

### Prototype 3 — SimPy-style process-based discrete-event simulation

Processes suspend while waiting for events or timeouts and resume when those events occur. This tests a process-oriented discrete-event programming model, distinct from a scheduler that merely stores callbacks.

### Prototype 4 — Mesa-style hybrid ABM

Recurring model or agent updates coexist with irregular scheduled events. The prototype will examine how regular activation and event-queue execution interact, including their clock boundaries and ordering.

### Prototype 5 — AnyLogic-style engine-level hybrid

The most sophisticated prototype will distinguish time-advancing steps from zero-duration event execution and support synchronous/asynchronous or mixed process execution where needed. It is a conceptual implementation target, not a requirement to reproduce proprietary AnyLogic internals or APIs.

## 3. Common experimental basis

The five prototypes should share, as far as practical:

- scenario definitions and input data;
- descriptions of the processes and their intended temporal semantics;
- comparable output and observation formats;
- a common run configuration and experiment harness;
- common identifiers and measurement conventions;
- reproducibility information, including seeds where stochastic behaviour is later introduced.

The shared harness must not force all prototypes to use the same scheduler internally. Each scheduler should remain genuine and independently inspectable. Differences required by an approach should be documented rather than hidden behind an abstraction that erases them.

Initial synthetic workloads should include:

1. predominantly regular activity;
2. sparse irregular events;
3. mixed regular and irregular activity;
4. simultaneous or same-time events;
5. cancellation and rescheduling as circumstances change;
6. processes operating at multiple temporal rates;
7. long inactive periods;
8. long-duration runs and increasing workload sizes.

These are workload families, not a final fixed benchmark suite. Exact scenario parameters and additional cases can be defined as implementation proceeds and recorded in the report.

## 4. Evaluation process — criteria deliberately not fixed in advance

The user has decided that final evaluation criteria should not be prescribed before evidence is collected. Therefore this protocol does not define a weighted scorecard, pass thresholds, ranking formula or preferred winner.

The study will proceed in stages:

1. Implement each prototype in the approved order.
2. Document its design, assumptions, process semantics and known limitations.
3. Establish correctness through focused tests and scenario checks.
4. Run the shared workloads and collect raw results and diagnostic observations.
5. Record anomalies, edge cases, reproducibility behaviour and implementation effort.
6. Compare results across prototypes, taking account of whether the compared semantics are genuinely equivalent.
7. Present the evidence and deliberate on evaluation criteria and interpretation.
8. Decide whether one or two implementations should be retained as final SDS capabilities, with reasons and documented trade-offs.

Measurements already identified as potentially informative include runtime, memory use, scaling with population and event counts, event-queue overhead, reproducibility, correctness, implementation complexity, testability and maintainability. Their final importance, weighting and any thresholds remain undecided until results are available.

Correctness and semantic fidelity must be considered before performance. A faster implementation is not preferable if it changes the intended model behaviour or silently omits relevant processes. Performance comparisons must state workload, configuration, environment and semantic equivalence assumptions.

## 5. Documentation deliverable and external reporting

Maintain a technical report throughout the experiment. It should be readable by an external technical audience and sufficiently detailed to reproduce or critically assess the comparison.

The report should include:

- motivation and research questions;
- concise explanation of the five time-advancement approaches;
- implementation architecture and key design decisions for each prototype;
- process semantics, event ordering and synchronisation rules;
- common harness, scenarios, configurations and measurement procedures;
- correctness and reproducibility checks;
- results, including raw or suitably summarised measurements;
- observed anomalies, limitations and threats to comparison validity;
- implementation and maintenance considerations;
- distinction between observations, interpretation and recommendations;
- final decision rationale once the evidence review is complete.

Do not present planned scenarios as completed experiments, estimates as measurements, or prototype behaviour as an established scientific result. Record software versions, commit identifiers, environment details and run configurations with results. Update the report incrementally as prototypes and experiments are completed.

## 6. Scope and approval boundaries

This workstream authorises scheduler prototypes, common experimental infrastructure, tests and associated documentation within V3.0.2.

It does not:

- select a final scheduler or approve one or two final implementations;
- pre-approve a scorecard, thresholds or winner;
- establish that event-driven or hybrid execution is inherently faster;
- approve births, deaths, migration, reproduction, gender roles, language, trade, warfare, institutions or any other substantive social mechanism;
- define a historical starting date, replay period or target duration;
- convert implementation conventions into universal scientific rules.

Any substantive model mechanism remains subject to separate research, specification and explicit approval.

## 7. Change history

| Date | Change | Status |
|---|---|---|
| 23 Dec 2026 | Initial approved protocol: five prototypes in easiest-to-most-difficult order; common experimental basis; correctness before performance; evaluation criteria deferred until results exist; external-audience methods/results report required. | APPROVED WORKSTREAM; IMPLEMENTATION PENDING |


### 23 December 2026 — explicit confirmation of experimental controls and reporting deliverable

The user explicitly confirmed all four experimental controls in the approved protocol: (1) common experimental scenarios, inputs and process definitions; (2) genuinely independent and inspectable scheduler implementations; (3) correctness and semantic fidelity before performance comparison; and (4) collection of results before final evaluation criteria or interpretation are decided. The user also explicitly confirmed the public-facing methods and results report as a required deliverable. This confirms the existing protocol; it does not add a preselected scorecard, thresholds, winner or scheduler choice.
