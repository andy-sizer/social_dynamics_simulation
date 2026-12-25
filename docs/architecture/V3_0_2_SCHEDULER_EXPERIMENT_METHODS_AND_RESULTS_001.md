# V3.0.2 Scheduler Experiment — Public Methods and Results Report

**Document ID:** V3-ARCH-SCHED-REPORT-001  
**Status:** Living report; five initial prototypes implemented; comparative evaluation pending  
**Date opened:** 23 December 2026  
**Canonical repository:** \`andy-sizer/social_dynamics_simulation\`

## Abstract

This report documents an experimental comparison of five scheduler approaches for the Social Dynamics Simulation (SDS). The objective is to implement and study the approaches under comparable workloads, then decide from the evidence whether one or two implementations should be retained. The study does not assume that fixed-step, event-driven or hybrid execution is inherently superior.

The five prototypes are being implemented in the approved easiest-to-most-difficult order: conventional fixed-step ABM; MASON-style event scheduler; SimPy-style process-based discrete-event simulation; Mesa-style hybrid ABM; and AnyLogic-style engine-level hybrid. All five prototypes now have initial independent Python implementations and prototype-specific contract CI results. No cross-prototype performance results are available.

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
| 1 | Conventional fixed-step ABM | Initial Python implementation, contract tests and CI committed; draft PR #52 | CI passed; no performance benchmark |
| 2 | MASON-style event scheduler | Initial priority-queue implementation, contract tests and CI committed; draft PR #53 | 22 contract tests and CI passed; no performance benchmark |
| 3 | SimPy-style process-based discrete-event simulation | Initial generator-process implementation, contract tests and CI committed; draft PR #54 | 16 contract tests and CI passed; no performance benchmark |
| 4 | Mesa-style hybrid ABM | Initial recurring-process plus irregular-event implementation, contract tests and CI committed; draft PR #55 | 9 contract tests and CI passed; no performance benchmark |
| 5 | AnyLogic-style engine-level hybrid | Initial time-advance plus zero-duration-event implementation, contract tests and CI committed; draft PR #56 | 10 contract tests and CI passed; no performance benchmark |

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

No comparative performance results are reported at this stage. All five prototypes have initial independent implementations and have passed their initial automated contract checks. It would therefore be premature to rank the approaches or infer which one will be preferable.

As the study proceeds, this section will be extended with reproducible measurements, observed behaviour, anomalies, implementation costs and limitations. Raw measurements will be distinguished from interpretation.

## 7. Decision status

No final scheduler has been selected. The possibility of retaining two complementary implementations remains open. Final evaluation criteria and any thresholds are deliberately deferred until the experimental results have been collected and reviewed.

## 8. Change log

| Date | Update |
|---|---|
| 23 Dec 2026 | Opened report; recorded approved methods and workload families; documented initial Prototype 1 implementation and successful contract CI. |


## 9. Prototype 2 — MASON-style event scheduler (initial implementation)

Prototype 2 has been implemented in `implementations/python/src/event_scheduler.py`, with contract tests in `implementations/python/tests/test_event_scheduler.py` and a dedicated CI workflow. The initial design uses a priority queue and numeric model time; one-off and fixed-rate recurring events; inclusive run horizons; deterministic ordering by time, priority and insertion sequence; cancellation and rescheduling; and fail-stop callback handling. The contract tests cover these semantics, including callbacks that cancel or reschedule themselves and rejection of re-entrant execution.

GitHub Actions run **51302073728** passed: Ruff lint, 22 contract tests and source/test compilation. Earlier lint and test failures were corrected before this successful run. The implementation has not yet been benchmarked or compared with Prototype 1. Its fixed-rate recurrence, numeric time representation, lazy heap invalidation and same-time child-event behaviour are documented design choices requiring review, not selected SDS-wide conventions.

**PR:** [#53 — V3.0.2 Prototype 2: MASON-style event scheduler](https://github.com/andy-sizer/social_dynamics_simulation/pull/53), draft and unmerged.


### Prototype 2 CI result

GitHub Actions run **51302073728** completed successfully: Ruff lint passed, **22 contract tests passed**, and source/test compilation passed. Earlier CI failures exposed import-formatting and contract-test issues; those were corrected before this successful run. This is initial automated engineering verification only. No runtime or memory benchmark has yet been performed, and no cross-scheduler comparison or selection is reported.


## 10. Prototype 3 — SimPy-style process-based DES (initial implementation)

Prototype 3 has an initial independent Python implementation in `implementations/python/src/process_des.py`. Generator processes suspend on non-negative timeouts or single-fire events and resume through a deterministic event queue. Event values are passed back into waiting generators; zero-time timeouts resume at the same model time; `run(until=t)` uses an inclusive horizon and `run()` drains the queue. The implementation is a focused process-DES prototype, not a full SimPy-compatible API.

Contract tests are in `implementations/python/tests/test_process_des.py`; a dedicated CI workflow has been added. GitHub Actions run **51302591544** passed: Ruff lint, 16 contract tests and source/test compilation. No performance claim is made.

**PR:** [#54 — V3.0.2 Prototype 3: SimPy-style process-based DES](https://github.com/andy-sizer/social_dynamics_simulation/pull/54), draft and unmerged.


### Prototype 3 CI result

GitHub Actions run **51302591544** completed successfully: Ruff lint passed, **16 contract tests passed**, and source/test compilation passed. This is initial automated engineering verification only. No runtime or memory benchmark has yet been performed, and no cross-scheduler comparison or selection is reported.


## 11. Prototype 4 — Mesa-style hybrid ABM (initial implementation)

Prototype 4 combines recurring staged ABM process activations with irregular one-off events in a shared deterministic queue. It uses a configurable fixed process interval; process stages and registration order; event time, priority and insertion-sequence ordering; and event cancellation/rescheduling. The implementation is independent of Mesa and does not depend on that package.

Implementation: `implementations/python/src/hybrid_abm.py`. Contract tests: `implementations/python/tests/test_hybrid_abm.py`. A dedicated CI workflow has been added. GitHub Actions run **51302996892** passed: Ruff lint, 9 contract tests and source/test compilation. No performance benchmark or comparison with the other prototypes has been conducted.

**PR:** [#55 — V3.0.2 Prototype 4: Mesa-style hybrid ABM scheduler](https://github.com/andy-sizer/social_dynamics_simulation/pull/55), draft and unmerged.


### Prototype 4 CI result

GitHub Actions run **51302996892** completed successfully: Ruff lint passed, **9 contract tests passed**, and source/test compilation passed. This is initial automated engineering verification only. No runtime or memory benchmark has yet been performed, and no cross-scheduler comparison or selection is reported.


## 12. Prototype 5 — AnyLogic-style engine-level hybrid (initial implementation)

Prototype 5 separates positive-duration time advancement from zero-duration discrete event execution. Registered time-advance processes receive intervals between integration-grid boundaries and event times; discrete callbacks execute at exact times and may split an integration interval. At a shared boundary, time advancement occurs before discrete callbacks. The initial implementation is synchronous and deterministic; it does not implement AnyLogic or asynchronous/concurrent execution.

Implementation: `implementations/python/src/engine_hybrid.py`. Contract tests: `implementations/python/tests/test_engine_hybrid.py`. A dedicated CI workflow has been added. GitHub Actions run **51303540191** passed: Ruff lint, 10 contract tests and source/test compilation.

**PR:** [#56 — V3.0.2 Prototype 5: AnyLogic-style engine-level hybrid](https://github.com/andy-sizer/social_dynamics_simulation/pull/56), draft and unmerged.


### Prototype 5 CI result

The first CI run exposed an event-queue unpacking error; the implementation was corrected and rerun. GitHub Actions run **51303540191** passed: Ruff lint, **10 contract tests**, and source/test compilation. The tests include the rule that time-advance processes cannot schedule retroactive events inside an interval already being advanced. This is initial engineering verification only; no performance comparison or scheduler selection is reported.


## 13. Cross-prototype implementation status — 23 December 2026

The approved five-prototype implementation sequence now has an initial independent Python implementation for each approach. Their dedicated GitHub Actions contract workflows have all passed: Prototype 1 run `51299682661`; Prototype 2 run `51302073728`; Prototype 3 run `51302591544`; Prototype 4 run `51302996892`; and Prototype 5 run `51303540191`. The recorded contract-test counts are 12, 22, 16, 9 and 10 respectively. These are prototype-specific tests and are not directly comparable measures of quality or coverage.

The next experimental stage is cross-prototype semantic review and the design of shared scenario definitions and comparable output capture. No performance benchmark has yet been run. No final evaluation criteria, weights, thresholds or scheduler choice have been set.

| Date | Update |
|---|---|
| 23 Dec 2026 | Recorded initial implementations and successful contract CI for Prototypes 2–5; corrected stale in-progress status notes. |


## 14. Cross-prototype semantic review and scenario specification

The initial semantic comparison is recorded in `docs/architecture/V3_0_2_SCHEDULER_CROSS_PROTOTYPE_SEMANTIC_REVIEW_001.md` (V3-ARCH-SCHED-CROSS-SEM-001). It distinguishes integer-tick fixed-step activation, numeric-time event callbacks, generator-process resumptions, recurring hybrid ABM activations and positive-duration engine advancement. It also identifies non-equivalent tie-breaking rules, different native support for cancellation/rescheduling, and differences in idle-period and multi-rate behaviour.

The review proposes eight scenario families (regular discrete activity; interval advancement; sparse events; mixed activity; same-time ordering; cancellation/rescheduling; multiple rates; and long inactive periods) and a neutral trace schema. Unsupported features are to be marked unsupported rather than emulated invisibly. The common harness must use thin public-API adapters and preserve scheduler-specific behaviour.

This is a scenario specification, not a completed harness or benchmark. No scenario adapters or cross-prototype correctness results are claimed yet. No performance criteria, weights, thresholds or scheduler choice have been set. The next work is prototype edge-case review followed by deterministic scenario-level adapters and tests; performance measurement follows only after correctness.

| Date | Update |
|---|---|
| 23 Dec 2026 | Completed initial cross-prototype semantic comparison and candidate S1–S8 scenario specification; recorded all five passing prototype-specific CI runs. |


## 15. Integration status — 24 December 2026

The seven experiment PRs (#52–#57 and #59) have been retargeted to the dedicated `v3.0.2` integration branch. They remain open and draft. The base-branch correction exposed shared-document and common-harness conflicts. These were resolved with explicit merge commits on all seven task branches; GitHub now reports all seven PRs clean and zero commits behind the integration base. No PR has been merged.

GitHub Actions compute allowance is exhausted. Earlier successful prototype-specific CI results recorded above remain historical results for the commits tested; they do not verify subsequent branch reconciliation or the later registry-event adapter correction. No new CI or performance benchmark is claimed.

| Date | Update |
|---|---|
| 24 Dec 2026 | Consolidated the five prototype reports and added current integration/verification constraints. |


## 16. Task-branch reconciliation milestone — 24 December 2026

All seven scheduler/event-logging task branches now include the `v3.0.2` integration base. PRs #52–#56 retain their individual prototype files; #57 carries the common harness; #59 carries S10/S14 and the registry-event adapter as an extension of #57. The #59 merge commit includes the reconciled #57 commit as a parent, preserving the intended dependency.

GitHub compare results show zero commits behind and merge state `clean` for all seven PRs. They remain open, draft and unmerged. No scheduler has been selected.

The branch reconciliation is a Git-level milestone only. GitHub Actions compute is exhausted; no post-reconciliation CI was run. The current adapter correction's three additional time-consistency tests and full reconciled suite remain unverified by execution. No performance benchmark has been run.

| Date | Update |
|---|---|
| 24 Dec 2026 | Consolidated prototype report and reconciled all seven task branches with `v3.0.2`; recorded clean mergeability and remaining verification gate. |


## 17. Prototype 2 post-CI static correction — 24 December 2026

Static review found and corrected a duplicated `field` import in the MASON-style event scheduler after the historical successful CI run 51302073728. The corrected source is on the Prototype 2 branch in commit `f8f8bbeb6685a4426bda573a2ceeaa1e3dc590a9`. The earlier CI run tested commit `5e4ec39a195ba024b2b26058b4ae0fdf37ec838d`, not the corrected branch head.

No post-correction lint or test result is available. This is recorded as a static source correction, not a new verification pass.
