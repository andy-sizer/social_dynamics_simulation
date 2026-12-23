# V3.0.2 Scheduler Experiment — Public Methods and Results Report

**Document ID:** V3-ARCH-SCHED-REPORT-001  
**Status:** Living report; experiment in progress  
**Date opened:** 23 December 2026  
**Canonical repository:** \`andy-sizer/social_dynamics_simulation\`

## Abstract

This report documents an experimental comparison of five scheduler approaches for the Social Dynamics Simulation (SDS). The objective is to implement and study the approaches under comparable workloads, then decide from the evidence whether one or two implementations should be retained. The study does not assume that fixed-step, event-driven or hybrid execution is inherently superior.

The five prototypes are being implemented in the approved easiest-to-most-difficult order: conventional fixed-step ABM; MASON-style event scheduler; SimPy-style process-based discrete-event simulation; Mesa-style hybrid ABM; and AnyLogic-style engine-level hybrid. At the opening of this report, only the first prototype has an initial implementation. No cross-prototype performance results are available.

## 1. Research question and scope

The principal engineering question is:

> Under comparable process semantics and workloads, what practical differences in correctness, behaviour, performance, reproducibility, complexity and maintainability arise from these five time-advancement approaches?

This is a scheduler-engineering study, not a scientific test of social-evolution hypotheses. It does not, by itself, establish any claim about human behaviour or social organisation.

## 2. Approaches under study

1. **Conventional fixed-step ABM:** a global clock advances by fixed increments and registered processes execute in explicit stages.
2. **MASON-style event scheduler:** a priority queue manages one-off and recurring events, with explicit ordering, cancellation and rescheduling.
3. **SimPy-style process-based discrete-event simulation:** processes suspend on events or timeouts and resume when those events occur.
4. **Mesa-style hybrid ABM:** recurring model or agent activation is combined with irregular scheduled events.
5. **AnyLogic-style engine-level hybrid:** time-advancing steps and zero-duration event execution are distinguished, with synchronous/asynchronous or mixed process execution where needed.

These labels describe implementation patterns to be explored. They do not imply dependency on, or exact reproduction of, the named software frameworks.

## 3. Comparative method

The prototypes will share scenario definitions, input data, intended process descriptions and comparable output conventions where practical. Each scheduler must remain a genuine, independently inspectable implementation; shared harness code must not conceal scheduler-specific behaviour.

Initial workload families are:

- predominantly regular activity;
- sparse irregular events;
- mixed regular and irregular activity;
- simultaneous or same-time events;
- cancellation and rescheduling;
- processes at multiple temporal rates;
- long inactive periods;
- long-duration runs and increasing workload sizes.

Correctness and intended process semantics are to be established before performance results are interpreted. The study will record workload and configuration details, software and environment versions, reproducibility information, anomalies and limitations.

The user has explicitly chosen not to predefine final evaluation criteria, weights, thresholds or a winner. Potentially informative measurements include runtime, memory use, scaling, event-queue overhead, reproducibility, implementation complexity, testability and maintainability. Their eventual importance and interpretation will be considered after results have been collected.

## 4. Prototype status

| Prototype | Approach | Implementation status | Results status |
|---|---|---|---|
| 1 | Conventional fixed-step ABM | Initial Python implementation and contract tests committed on a feature branch | Automated contract CI passed; no performance benchmark yet |
| 2 | MASON-style event scheduler | Not started | None |
| 3 | SimPy-style process-based discrete-event simulation | Not started | None |
| 4 | Mesa-style hybrid ABM | Not started | None |
| 5 | AnyLogic-style engine-level hybrid | Not started | None |

## 5. Prototype 1 — initial implementation

Prototype 1 is implemented in \`implementations/python/src/fixed_step_abm.py\`.

Its initial semantics are:

- global integer clock starting at tick zero;
- each registered process executes once per tick;
- process execution ordered by integer stage, then registration order;
- a call at tick t represents interval [t, t+1);
- process registration closes when the first run call begins;
- a process failure marks the scheduler unusable, because partial tick side effects cannot safely be replayed.

Contract tests are in \`implementations/python/tests/test_fixed_step_abm.py\`. They cover deterministic ordering, repeated run continuation, input validation, registration constraints and fail-stop behaviour.

GitHub Actions workflow run **51299682661** completed successfully. Formatting/lint, contract tests and compilation all passed. This is software verification, not a performance result or evidence of scientific validity.

Known limitations include the absence of irregular events, cancellation/rescheduling, stochastic activation, asynchronous execution, multiple clocks, continuous time and rollback of partial process side effects.

## 6. Results and interpretation

No comparative performance results are reported at this stage. The first prototype has passed its initial automated contract checks, but the other four prototypes have not yet been implemented. It would therefore be premature to rank the approaches or infer which one will be preferable.

As the study proceeds, this section will be extended with reproducible measurements, observed behaviour, anomalies, implementation costs and limitations. Raw measurements will be distinguished from interpretation.

## 7. Decision status

No final scheduler has been selected. The possibility of retaining two complementary implementations remains open. Final evaluation criteria and any thresholds are deliberately deferred until the experimental results have been collected and reviewed.

## 8. Change log

| Date | Update |
|---|---|
| 23 Dec 2026 | Opened report; recorded approved methods and workload families; documented initial Prototype 1 implementation and successful contract CI. |
