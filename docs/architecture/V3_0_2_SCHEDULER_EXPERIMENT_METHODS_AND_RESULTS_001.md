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

No comparative performance results are reported at this stage. The first prototype has passed its initial automated contract checks, but the other four prototypes have not yet been implemented. It would therefore be premature to rank the approaches or infer which one will be preferable.

As the study proceeds, this section will be extended with reproducible measurements, observed behaviour, anomalies, implementation costs and limitations. Raw measurements will be distinguished from interpretation.

## 7. Decision status

No final scheduler has been selected. The possibility of retaining two complementary implementations remains open. Final evaluation criteria and any thresholds are deliberately deferred until the experimental results have been collected and reviewed.

## 8. Change log

| Date | Update |
|---|---|
| 23 Dec 2026 | Opened report; recorded approved methods and workload families; documented initial Prototype 1 implementation and successful contract CI. |


## 9. Prototype 2 — MASON-style event scheduler (initial implementation)

Prototype 2 has been implemented in `implementations/python/src/event_scheduler.py`, with contract tests in `implementations/python/tests/test_event_scheduler.py` and a dedicated CI workflow. The initial design uses a priority queue and numeric model time; one-off and fixed-rate recurring events; inclusive run horizons; deterministic ordering by time, priority and insertion sequence; cancellation and rescheduling; and fail-stop callback handling. The contract tests cover these semantics, including callbacks that cancel or reschedule themselves and rejection of re-entrant execution.

At this report update, the GitHub Actions run is in progress. No test result is claimed until it completes. The implementation has not yet been benchmarked or compared with Prototype 1. Its fixed-rate recurrence, numeric time representation, lazy heap invalidation and same-time child-event behaviour are documented design choices requiring review, not selected SDS-wide conventions.

**PR:** [#53 — V3.0.2 Prototype 2: MASON-style event scheduler](https://github.com/andy-sizer/social_dynamics_simulation/pull/53), draft and unmerged.


### Prototype 2 verification update

Initial automated runs exposed lint/import-formatting issues and a test expectation mismatch; the relevant source and tests were corrected. Additional contract coverage now checks scheduler-scoped event handles, large integer model times and recurrence-preserving rescheduling. The latest CI run is pending, so this report does not yet claim a passing result for Prototype 2. Earlier failed runs remain part of the development history and are not counted as successful verification.


### Prototype 2 CI result

GitHub Actions run **51302073728** completed successfully: Ruff lint passed, **22 contract tests passed**, and source/test compilation passed. Earlier CI failures exposed import-formatting and contract-test issues; those were corrected before this successful run. This is initial automated engineering verification only. No runtime or memory benchmark has yet been performed, and no cross-scheduler comparison or selection is reported.


## 10. Prototype 3 — SimPy-style process-based DES (initial implementation)

Prototype 3 has an initial independent Python implementation in `implementations/python/src/process_des.py`. Generator processes suspend on non-negative timeouts or single-fire events and resume through a deterministic event queue. Event values are passed back into waiting generators; zero-time timeouts resume at the same model time; `run(until=t)` uses an inclusive horizon and `run()` drains the queue. The implementation is a focused process-DES prototype, not a full SimPy-compatible API.

Contract tests are in `implementations/python/tests/test_process_des.py`; a dedicated CI workflow has been added. At this report update, CI is queued/in progress. No passing test result or performance claim is reported yet.

**PR:** [#54 — V3.0.2 Prototype 3: SimPy-style process-based DES](https://github.com/andy-sizer/social_dynamics_simulation/pull/54), draft and unmerged.


### Prototype 3 CI result

GitHub Actions run **51302591544** completed successfully: Ruff lint passed, **16 contract tests passed**, and source/test compilation passed. This is initial automated engineering verification only. No runtime or memory benchmark has yet been performed, and no cross-scheduler comparison or selection is reported.


## 11. Prototype 4 — Mesa-style hybrid ABM (initial implementation)

Prototype 4 combines recurring staged ABM process activations with irregular one-off events in a shared deterministic queue. It uses a configurable fixed process interval; process stages and registration order; event time, priority and insertion-sequence ordering; and event cancellation/rescheduling. The implementation is independent of Mesa and does not depend on that package.

Implementation: `implementations/python/src/hybrid_abm.py`. Contract tests: `implementations/python/tests/test_hybrid_abm.py`. A dedicated CI workflow has been added. CI is queued/in progress at this report update; no passing result is claimed yet. No performance benchmark or comparison with the other prototypes has been conducted.

**PR:** [#55 — V3.0.2 Prototype 4: Mesa-style hybrid ABM scheduler](https://github.com/andy-sizer/social_dynamics_simulation/pull/55), draft and unmerged.


### Prototype 4 CI result

GitHub Actions run **51302996892** completed successfully: Ruff lint passed, **9 contract tests passed**, and source/test compilation passed. This is initial automated engineering verification only. No runtime or memory benchmark has yet been performed, and no cross-scheduler comparison or selection is reported.


## 12. Prototype 5 — AnyLogic-style engine-level hybrid (initial implementation)

Prototype 5 separates positive-duration time advancement from zero-duration discrete event execution. Registered time-advance processes receive intervals between integration-grid boundaries and event times; discrete callbacks execute at exact times and may split an integration interval. At a shared boundary, time advancement occurs before discrete callbacks. The initial implementation is synchronous and deterministic; it does not implement AnyLogic or asynchronous/concurrent execution.

Implementation: `implementations/python/src/engine_hybrid.py`. Contract tests: `implementations/python/tests/test_engine_hybrid.py`. A dedicated CI workflow has been added. CI is queued/in progress at this report update; no passing result is claimed yet.

**PR:** [#56 — V3.0.2 Prototype 5: AnyLogic-style engine-level hybrid](https://github.com/andy-sizer/social_dynamics_simulation/pull/56), draft and unmerged.


### Prototype 5 CI result

The first CI run exposed an event-queue unpacking error; the implementation was corrected and rerun. GitHub Actions run **51303540191** passed: Ruff lint, **10 contract tests**, and source/test compilation. The tests include the rule that time-advance processes cannot schedule retroactive events inside an interval already being advanced. This is initial engineering verification only; no performance comparison or scheduler selection is reported.


## 13. Common scenario catalogue and trace schema — initial harness foundation

The first shared harness layer has been added in `implementations/python/src/scheduler_experiment.py`. It defines capability profiles for all five prototypes, nine initial scenario definitions, a capability-based applicability matrix, a scheduler-neutral trace record and exact trace comparison helper. The purpose of the applicability matrix is to prevent artificial emulation of unsupported features: for example, irregular event times are not quantised to fixed ticks merely to make the fixed-step scheduler appear to support them.

Tests are in `implementations/python/tests/test_scheduler_experiment.py`; a dedicated CI workflow has been added. The current PR contains the catalogue and trace foundation only. Scheduler-specific adapters, executable shared workloads and end-to-end trace comparisons remain outstanding. CI is queued/in progress at this report update. No benchmarks or final evaluation criteria have been introduced.

**PR:** [#57 — V3.0.2 common scheduler scenario catalogue and trace schema](https://github.com/andy-sizer/social_dynamics_simulation/pull/57), draft and unmerged.


### Common harness foundation CI result

GitHub Actions run **51304183179** passed: Ruff lint, **12 contract tests**, and source/test compilation. The tests verify profile/scenario catalogue integrity, explicit capability exclusions, trace sequence and payload ordering, immutable snapshots, validation and mismatch reporting. Scenario adapters and executable common workloads remain outstanding; this is not yet an end-to-end scheduler comparison.


### First executable common scenario — S03

A first adapter now executes S03 (same-time ordering) across all five scheduler implementations. Each schedules three tasks for time zero and produces the common observable order task-a, task-b, task-c. The native mapping differs: fixed-step uses stages, event schedulers use priorities, and the process DES uses insertion order because it has no explicit priority API. Mapping notes are included in results. CI has been expanded to cover both the scenario catalogue and these adapters; the latest run is pending. This is the first shared workload, not yet a broad comparison or performance experiment.


### S03 cross-scheduler execution result

GitHub Actions run **51305037049** passed: Ruff lint, **19 combined catalogue and adapter tests**, and compilation. The S03 same-time ordering scenario executed against all five actual prototype implementations and produced the expected common observable trace. The CI workflow checks out each prototype branch independently; the adapters do not duplicate or replace scheduler code. Prototype 1's fixed-step clock ends at boundary time 1 after its tick-0 activation, whereas the other S03 schedulers finish at time 0; this native boundary distinction is retained in each ScenarioRun rather than hidden. This is a correctness/trace result only, not a performance comparison.


### S02 irregular-event execution added

A second executable shared workload now exercises irregular event times 0.5, 1.75 and 2.0 through Prototypes 2–5. The process DES uses generator timeouts; the other three use native event scheduling. The fixed-step prototype is excluded rather than given a polling or quantisation workaround. The adapters compare the common observable event trace and final time while retaining scheduler-specific mapping notes. Combined CI is pending at this report update; no S02 passing result is claimed yet.


### S02 and S03 combined CI result

GitHub Actions run **51305410377** passed: Ruff lint, **24 combined catalogue/adapter tests**, and compilation. S03 passed across all five prototypes; S02 passed across Prototypes 2–5, with fixed-step explicitly excluded. The test workflow checks out the five prototype branches independently and executes adapters against the actual implementations. These are deterministic trace/correctness results only; no performance measurements have been taken.


### S04 mixed regular/irregular workload added

A third common workload combines regular activity at times 0 and 1 with irregular events at 0.5 and 1.5. Native adapters are implemented for Prototypes 2–5: recurring plus one-off events; independent generator processes; recurring staged processes plus irregular events; and positive-time advancement split by discrete events. Prototype 1 is excluded because the irregular times are not on its fixed tick grid. Combined CI is pending; no S04 passing result is claimed yet.


### S04 mixed regular/irregular execution result

GitHub Actions run **51305974417** passed: Ruff lint, **29 combined catalogue/adapter tests**, and compilation. S03 passed across all five implementations; S02 and S04 passed across Prototypes 2–5. The fixed-step scheduler remains excluded from the off-grid irregular scenarios. The adapter traces match the common expected outputs, while each mapping note records the native process/event representation. No performance measurements have been taken.


### S05 cancellation/rescheduling and S06 sparse-interval workloads added

S05 now exercises native cancellation and rescheduling on Prototypes 2, 4 and 5; Prototypes 1 and 3 are excluded because the current APIs do not expose these operations. S06 schedules two events separated by a long inactive interval on Prototypes 2–5; fixed-step is excluded from sparse-event comparison. The engine-hybrid scheduler was adjusted to skip empty integration boundaries when no time-advance process is registered. Combined CI is pending; no passing result is claimed yet.


### S05 and S06 execution results

GitHub Actions run **51306373704** passed: Ruff lint, **38 combined catalogue/adapter tests**, and compilation. S05 cancellation/rescheduling passed on Prototypes 2, 4 and 5. S06 long-inactive-interval trace passed on Prototypes 2–5. The separate engine-hybrid CI run **51306336726** passed after the engine was adjusted to skip empty integration boundaries when no time-advance process is registered. These results verify scenario traces and contracts; they do not establish relative runtime or memory performance.


## 15. Additional common scenario adapters — S01 and S07–S09

The common harness has now been extended beyond S02–S06:

- **S01 regular activity** has native adapters for all five prototypes. Each records three regular observations at model times 0, 1 and 2. P1 completes its third activation as interval [2,3), so its final boundary is 3; the other implementations finish at time 2. P5 uses three one-off callbacks on a regular grid because it exposes interval advancement and one-off events, not a recurring discrete-event convenience method. The common trace is identical, while mapping notes preserve these differences.
- **S07 multiple activity rates** has native adapters for P2 and P3 only. Two activities run at intervals 1 and 2. Their same-time order at t=2 differs because P2 uses explicit priorities and P3 uses process-resumption insertion order; the scenario-specific expected traces preserve that difference.
- **S08 process suspension and event waiting** exercises P3 timeout suspension followed by a single-fire event wait and value delivery.
- **S09 positive-time advancement and zero-time events** exercises P5 interval advancement split by discrete events, including an event at an integration boundary.

The additional adapter tests have been committed, but CI for this latest extension has not yet been observed as passing. The previous S02–S06 run **51306373704** passed 38 catalogue/adapter tests. The next verification gate is the full expanded suite. No performance benchmark or scheduler-selection decision has been made.


### Expanded S01–S09 common harness CI result — 23 December 2026

GitHub Actions run **51308303608** completed successfully on the expanded common harness commit `05b55561e398b76085132c6e99c51b24995e99a5`. Ruff lint passed, **58 combined catalogue/adapter tests passed**, and source/test compilation passed. S01 passed across all five prototypes; S02 and S04 passed across Prototypes 2–5; S03 passed across all five; S05 passed across Prototypes 2, 4 and 5; S06 passed across Prototypes 2–5; S07 passed on Prototypes 2 and 3 with native tie-order differences preserved; S08 passed on Prototype 3; and S09 passed on Prototype 5. Unsupported capabilities remain explicitly excluded. These are scenario correctness/trace results, not performance measurements or evidence that the scheduler semantics are interchangeable.

The same PR head also triggered repository-wide workflows. Python CI run **51308303650** failed during test collection because the generic V2/V3 Python job sets `PYTHONPATH=src` and does not load the separate prototype source trees required by `test_scheduler_adapters.py` (`ModuleNotFoundError: engine_hybrid`). Python Code Quality run **51308303698** passed Ruff lint for its existing allow-list but failed formatting checks on the four new scheduler experiment files. These are integration/formatting failures, not failures in the dedicated common-harness run. They must be resolved before treating the PR as fully green. No performance benchmark, evaluation scorecard, thresholds or scheduler winner has been selected.


### Repository-wide integration checks and formatting follow-up — 23 December 2026

The first expanded run exposed integration failures in the generic Python CI and Ruff formatting workflow. These were addressed without weakening the dedicated scenario checks: the scheduler adapter/catalogue tests are excluded from the generic V2 coverage job because they require prototype source trees checked out by the dedicated harness workflow; the scheduler source/tests were added to the Python quality allow-list and Ruff-formatted.

Follow-up GitHub Actions results on workflow-adjusted commit `9309320e0a7e79f43129a4a3361fa81901b1ee61`:
- Python Code Quality run **51310745267** passed Ruff lint and formatting; the formatter changes were committed as `fba8fb66a1ad6e6c4d8ea0e592660d0a14a68df4`.
- Python CI run **51310745268** passed **497 tests**, with **100.00% line coverage and 100.00% branch coverage** for the existing V2 coverage target. Scheduler adapter tests remain independently exercised in the common harness.
- Common scheduler harness run **51310745441** passed the expanded suite.
- H0 CI run **51310745370** passed.

The temporary formatter auto-commit step was removed and the quality workflow restored to read-only strict formatting checks in commit `8e115145810be816a80852247814676713e31e87`. GitHub marked bot-triggered follow-up runs on the formatter commit as `action_required`, so there is no fresh workflow execution on the final workflow-restoration commit. The actual formatted files passed `ruff format --check` in run `51310745267` before being committed. No performance benchmark or scheduler selection has been made.


### Initial S01–S09 semantic review — 23 December 2026

An initial source-and-test review is recorded in `docs/architecture/V3_0_2_SCHEDULER_SCENARIO_SEMANTIC_REVIEW_001.md` (V3-ARCH-SCHED-SEM-REVIEW-001). No correctness defect was identified in the reviewed S01–S09 paths, but the review explicitly limits that statement to the tested traces. Coverage gaps include equal-priority/equal-stage tie-breaking, zero-time event chains, run-horizon partitioning, broader multi-rate behaviour, multiple event waiters, cancellation at callback lifecycle boundaries, and failure/recovery trace semantics. S09 is not numerical solver validation; S06 is not a performance measurement. Candidate follow-up scenarios S10–S14 are proposed for deliberation only and have not been approved for implementation. Performance benchmarking remains deferred pending correctness coverage deliberation.


### Fresh full PR CI verification — 23 December 2026

A fresh complete GitHub Actions run has now passed on the current PR #57 head `cf134e1af67a28bafd9a6f1dd43682c7c69b84b2`. All four checks are green: common scheduler harness run `51311547728` (**58 passed**); H0 contract run `51311547749` (**75 passed**, 95.35% measured coverage against its configured threshold); general Python CI run `51311547801` (**497 passed**, 100.00% line and branch coverage for the existing V2 target); and Python Code Quality run `51311547890` (Ruff lint and strict `ruff format --check` passed). This resolves the earlier adapter-import and formatting integration failures, and the prior `action_required` gap is superseded by fresh successful runs on the current PR head. PR #57 remains draft and unmerged. No scheduler performance benchmark or selection has been made.


## 17. Correctness extension: S10 and S14 — 23 December 2026

Following deliberation, the user authorised implementation of two additional correctness scenarios before performance benchmarking.

### S10 — equal-priority/equal-stage tie-breaking

All five prototypes receive three simultaneous activities in deliberately reversed registration/insertion order, with every priority or stage equal. The scenario records the native secondary ordering rule rather than imposing a common order:
- P1: equal stage, then process registration order.
- P2: equal priority, then event insertion sequence.
- P3: same-time process resumption/insertion sequence.
- P4: equal stage, then process registration sequence.
- P5: equal priority, then event insertion sequence.

The expected trace is intentionally scheduler-native. This scenario complements S03, which supplied distinct ordering values and therefore did not expose secondary tie-breaking.

### S14 — split run-horizon continuity

Each prototype is run from the same initial state to total horizon 5 in two forms: one uninterrupted run, and adjacent runs over [0, 2] and [2, 5]. The test compares observable activation/event traces, final model time and accumulated state. P5's internal positive-time interval segmentation is deliberately not compared; only the accumulated result and discrete event trace are compared.

Implementation is on branch `v3.0.2-scheduler-s10-s14-ci-refresh`, draft PR [#59](https://github.com/andy-sizer/social_dynamics_simulation/pull/59), targeting `v3.0.1`. The earlier PR #58 was closed and superseded after its initial CI exposed formatting and one expected-count issue; both were addressed before this replacement PR. On the replacement PR head, the common scheduler harness passed, H0 contract CI passed, and general Python CI passed. The first Code Quality run found three files requiring Ruff formatting; those files have now been reformatted and a fresh complete CI rerun is pending.

These scenarios address two specific gaps in the S01–S09 semantic review. They do not certify general scheduler correctness, add performance criteria, or select a scheduler. No benchmark or scheduler-selection decision has been made.


### S10/S14 replacement-PR verification — 23 December 2026

On PR #59 head `1114f52ee8e5b0d5be5a5e176ea4883bbfe03737`, common scheduler harness run `51313260714` passed, H0 contract run `51313260866` passed, and general Python CI run `51313260735` passed. Python Code Quality run `51313260731` passed Ruff lint but failed the strict format check on `scheduler_adapters.py`, `scheduler_experiment.py` and `test_scheduler_adapters.py`. A formatting-only correction has since been committed to the PR branch; fresh CI is pending. The S10/S14 correctness tests themselves passed in the common harness. This is not a performance result or scheduler-selection decision.

## Evaluation direction raised — scheduler retention and run-time switching (23 December 2026)

The user has raised an additional design possibility: retain all five scheduler implementations and provide a way to select among them, potentially switching during a simulation run rather than only at run start. This is an evaluation consideration for deliberation; it is not yet an approved implementation requirement or a decision to retain all five.

The evaluation must therefore examine scheduler features and operational flexibility, not just aggregate runtime or memory measurements. In particular, it should distinguish:

1. **Run-level selection:** choosing a scheduler before execution.
2. **Pause/resume:** stopping at a defined, inspectable point and continuing without changing observable model behaviour.
3. **Mid-run scheduler migration:** transferring a live simulation from one scheduler to another and continuing from equivalent state.
4. **Breakpoint-like control:** pausing at a requested model time, before/after a named event or phase, or when a defined model condition becomes true; inspecting state; and optionally changing scheduler before resuming.

Mid-run migration is not assumed to be equally feasible for all prototypes. It may require a scheduler-neutral checkpoint contract covering model time, model state, pending work, recurrence rules, event ordering metadata, cancellation state, process suspension state and random-number-generator state. Scheduler-specific process continuations may be difficult to serialize or translate; in particular, generator-based suspended processes may not be safely portable. These are questions to test, not capabilities to claim.

Future evaluation should include a descriptive capability/feature comparison alongside measured results. Candidate dimensions include native scheduling features, supported event/process semantics, determinism and tie-breaking, cancellation/rescheduling, sparse-time behaviour, pause/resume, checkpoint portability, breakpoint support, cross-scheduler migration, observability, implementation complexity and operational overhead. Unsupported capabilities must be reported honestly rather than silently emulated. No scoring weights, thresholds or preferred scheduler are set by this note.

A useful next research step, after the current correctness CI is clean, is to define a scheduler-neutral pause/checkpoint/resume experiment and identify safe switching boundaries. The current S14 split-horizon scenario demonstrates continuation within the same scheduler; it does **not** demonstrate migration between schedulers.

**Status:** evaluation direction recorded; no implementation or retention decision approved.


## Source-level correctness review and feature comparison — 23 December 2026

### Correctness review status

A bounded source review covered the five scheduler implementations and common scenario adapters S01–S10 and S14. No correctness defect was identified in the reviewed S10/S14 paths. S10 now also repeats each scheduler run and compares the trace to test repeatability. S14 compares split and uninterrupted execution within each scheduler, including accumulated state and final time. The review is not a general correctness certification; scenario gaps and checkpoint/migration limitations are recorded in the semantic review.

Fresh CI had passed on commit `6a0a039e99cfc19252b85535bd068d6cfd89a7c1` (58 common-harness tests, 75 H0 tests, 497 general Python tests, Ruff lint and strict formatting). A further S10 repeatability assertion and removal of the temporary Ruff diagnostic command were committed afterwards; fresh CI for those newest changes remains pending.

### Descriptive scheduler feature comparison

| Dimension | P1 Fixed-step ABM | P2 MASON-style event | P3 SimPy-style process DES | P4 Mesa-style hybrid ABM | P5 AnyLogic-style engine hybrid |
|---|---|---|---|---|---|
| Time advancement | Global integer ticks; one interval per tick | Jumps to next due event, then requested horizon | Jumps to next process timeout/event | Recurring ABM steps plus irregular event queue; can jump across idle periods when no recurring process is due | Advances positive-duration intervals, split by integration boundaries and discrete events |
| Regular activity | Every process each tick | Native recurring events | Generator processes yield timeouts | Registered recurring staged processes | Time-advance callbacks over intervals; regular discrete callbacks can be scheduled explicitly |
| Irregular events | Not native | Native one-off events | Native timeout/process scheduling | Native one-off events | Native zero-duration discrete events |
| Same-time ordering | Stage, then registration sequence | Priority, then insertion sequence | Process/event insertion sequence; no explicit priority in this prototype | Time, priority/stage, then insertion sequence | Priority, then insertion sequence; time-advance processes run before events at a shared boundary |
| Cancellation/rescheduling | Not exposed | Native event handles | Not exposed in current prototype API | Native event handles | Native event handles |
| Multiple rates | Global tick only | Multiple recurring intervals | Independent generator processes with different timeouts | Current recurring ABM process model uses a common step size | One integration grid; no native independent recurring discrete-process rates in the current prototype |
| Suspension/event waiting | Not exposed | Not exposed as process continuation | Native generator suspension and single-fire event waiting | Not exposed | Not exposed as generator-style process waiting |
| Sparse inactive periods | Still advances every tick | Advances directly between due events | Suspended processes resume at due times | Can skip when no recurring process requires activation; recurring processes continue on their step grid | Can advance directly between events when no time-advance process is registered |
| Positive-time interval integration | No | No | No | No | Yes; time-advance processes receive start/end/delta intervals |
| Run continuation | Repeated run(steps) calls preserve scheduler/process state | Repeated run_until calls preserve queue and clock | Repeated run(until) calls preserve generators and environment | Repeated run_until calls preserve recurring process state | Repeated run_until calls preserve integration grid, event queue and registered processes |
| Main portability concern | Tick and process registration state | Queue, handles, recurrence and tie-break metadata | Suspended generator continuation is difficult to serialize/translate | Process state plus recurring/event queue state | Integration state, next grid boundary, process state and event queue |

This is a descriptive comparison of the current prototypes and their public APIs, not a ranking. Capability labels are version-specific and should be revisited if a prototype API changes. The common harness deliberately does not emulate unsupported features.

### Interpretation boundaries

- P2/P4/P5 share priority-queue concepts but differ in how recurring work and positive-time advancement are represented.
- P3's generator model provides the clearest native process suspension and event-waiting semantics, but opaque live generator continuations are a significant obstacle to portable checkpoints.
- P5 is the only current prototype with explicit positive-duration interval callbacks separated from zero-duration events.
- P1 is the simplest regular-tick model and provides a useful baseline, but it cannot natively represent off-grid event times or sparse event-only advancement.
- The fact that all five pass a shared trace scenario does not establish that their internal states can be migrated between schedulers.
- No performance benchmark, scorecard, weights, thresholds, retention decision or preferred scheduler is introduced here.

### S10 scope clarification — 23 December 2026

The user confirmed that **S10 remains a scheduler-correctness test only**. Its purpose is to expose and verify each prototype's behaviour when activities share the same scheduled time and equal priority/stage, including the effect of registration/insertion order and repeatability. S10 does not prescribe the scientifically appropriate treatment of simultaneous social decisions or interactions in the future SDS model. Those rules must be designed separately for each substantive model process where relevant. No general social-interaction ordering policy is implied by the scheduler test.


## Deliberation note — classifying simultaneous social interactions — 23 December 2026

The initial six-item list mixed distinct analytical dimensions. It is therefore refined here as a **provisional framework for deliberation**, not a closed taxonomy or an approved model rule.

### A. Temporal status: what does “same time” mean?

1. **Known temporal order:** evidence or model assumptions establish that one action precedes another, even if both were previously placed in one coarse time bucket.
2. **Genuine concurrency:** actions occur within the model's temporal resolution without a meaningful causal precedence.
3. **Unknown order:** actions may have occurred in sequence, but available evidence does not establish which came first.
4. **Coupled or reciprocal process:** actions and responses unfold together over an interval; representing them as isolated instantaneous events may be misleading.

Equal scheduler timestamps are not sufficient to distinguish these cases. The model's temporal resolution and evidence assumptions must be stated.

### B. Dependency: how do the actions relate?

- **Independent / commutative:** applying the actions in either order produces the same relevant state and outcome. Commutativity is a property to test, not itself a resolution mechanism.
- **Dependent but order-insensitive under a defined joint rule:** actions interact, but a batch or joint rule can resolve them without inventing a sequence.
- **Order-sensitive:** the first action can change the conditions or options available to the next.
- **Reciprocal / jointly endogenous:** each action changes the other's meaning or outcome, potentially requiring a process-level rather than event-by-event representation.

### C. Resolution mechanism: what does the model do?

Candidate mechanisms include:
1. **Deterministic sequential execution**, where a justified precedence rule exists.
2. **Randomised sequential execution**, using an explicit, reproducible randomisation rule where no precedence is justified and sequential interaction is nevertheless required.
3. **Batch / collective resolution**, where all relevant claims or actions are gathered and jointly evaluated.
4. **Rule- or constraint-based resolution**, applying a documented social, institutional, physical or resource rule.
5. **Probabilistic joint allocation**, where uncertainty is represented directly rather than by an arbitrary event order.
6. **Temporal refinement or deferral**, where the model resolves a known sequence at finer resolution, or waits for a process boundary/information state that makes resolution meaningful.

These mechanisms can be combined. For example, a batch of claims may be evaluated under an explicit rule, with probabilistic allocation among equally eligible claimants.

### D. Proposed analysis sequence for each interaction type

1. Define the substantive interaction and the state it can change.
2. Establish the temporal status: ordered, genuinely concurrent, unknown-order, or reciprocal.
3. Determine dependencies and test whether order changes the outcome.
4. Identify plausible resolution mechanisms and the evidence or assumptions supporting each.
5. Specify what is recorded for reproducibility and later sensitivity analysis.
6. Compare alternatives where the evidence does not identify one uniquely.

This avoids treating scheduler tie-breaking as social causation. It also avoids assuming that every interaction must use one universal resolution policy.

**Status:** conceptual clarification for deliberation only. No taxonomy is declared exhaustive; no default, scientific rule, architecture, parameterisation or implementation is approved. S10 remains strictly a scheduler-correctness test.

## Framework stress test — contrasting social situations — 23 December 2026

The provisional framework was tested conceptually against contrasting situations. These are analytical examples, not empirical claims, calibrated scenarios or approved mechanisms.

| Situation | Temporal status to establish | Dependency / order sensitivity | Plausible modelling treatments | What the test reveals |
|---|---|---|---|---|
| **1. Independent movement by two individuals** | Actions may be concurrent, or merely recorded in the same time interval. | Usually independent if neither movement changes the other's route, access or constraints; commutative in that bounded case. | Apply both state changes independently; sequence is harmless if commutativity is demonstrated. | The framework correctly avoids inventing a social interaction where there is none. A shared timestamp alone does not create interdependence. |
| **2. Two households approach a resource site** | Their actual arrival order may be known, genuinely concurrent at the chosen resolution, or unknown because observations are coarse. | Independent while access is unconstrained; order-sensitive once arrival affects access, congestion or remaining stock. | Preserve known order; refine time if meaningful; use a seeded order only as an explicit uncertainty assumption; or batch arrivals if the process is genuinely simultaneous. | The same pair of actions can move between dependency classes as the state changes. Classification must be conditional on the interaction context, not fixed by actor or event type alone. |
| **3. Several claimants seek a limited shared resource** | Claims may be simultaneous, overlapping over an interval, or sequential with uncertain ordering. | Jointly constrained and potentially order-sensitive; one claimant's allocation changes what remains for others. | Batch allocation; explicit access/priority rules; probabilistic allocation among eligible claimants; or a justified sequential process. | “Collective/batch” is a resolution mechanism, but it needs a separate allocation rule. Batch processing by itself does not specify who receives what. |
| **4. Reciprocal negotiation or bargaining** | Not a set of independent instantaneous events: offers, responses and revisions unfold over an interval. | Strongly reciprocal; each contribution changes the options and information available to the other parties. | Represent an interaction process with stages or continuous/interval evolution; use event boundaries for offers and responses; resolve termination under explicit conditions. | A simple simultaneous-event taxonomy is insufficient if it assumes each action can be resolved once. Some social interactions are processes with internal temporal structure. |
| **5. A group makes a collective decision** | Individual preferences or votes may be elicited concurrently, followed by a distinct decision event. | Inputs may be independent until aggregated; the outcome is jointly determined and may depend on an institutional rule. | Gather inputs, then apply a documented voting, consensus, threshold or other decision procedure; represent abstention and unresolved outcomes if relevant. | The framework needs to distinguish simultaneous inputs from the later collective outcome. The rule is part of the social institution, not a scheduler tie-break. |
| **6. Two groups attempt to use the same passage or temporary meeting place** | Entry times may be ordered, overlapping, or uncertain; the interaction may persist while both groups occupy the constrained space. | Coupled through capacity and mutual interference; order may affect waiting, displacement or access. | Explicit capacity/queue rule; batch admission; negotiated access; or finer temporal modelling. | Capacity constraints and duration of occupancy matter. A single timestamp is not enough; the model may need intervals and resource occupancy state. |

### Results of the stress test

The three-axis framework classifies the examples without requiring one universal resolution rule. It also exposes several refinements:

1. **Partial ordering:** events need not be wholly sequential or wholly simultaneous. Some actions may have known precedence while others are concurrent or unordered. The representation should permit a partial order rather than force a total sequence.
2. **Overlapping intervals:** social actions and interactions can have duration. Two processes may overlap without beginning or ending together. A point-event-only description is inadequate for negotiation, occupancy and other sustained interactions.
3. **State- and context-dependent dependency:** two actions may be independent in one state and order-sensitive in another (for example, before and after a resource becomes scarce). Dependency should be assessed against the relevant state variables and constraints.
4. **Mechanism versus rule:** batch execution is not a complete allocation policy. A batch may require a separate rule, probability model, negotiation process or constraint solver. The mechanism and its substantive rule should be documented separately.
5. **Inputs versus collective outcome:** a group decision may comprise concurrent individual inputs followed by an aggregation and decision process. These should not be collapsed into one undifferentiated simultaneous event.
6. **Outcome criteria:** fairness, efficiency, legitimacy, stability and distributional consequences are criteria for evaluating a rule's consequences, not scheduler mechanisms. They may be relevant to scientific analysis but must not be silently embedded in the scheduler.

### Assessment

The framework passes this initial conceptual stress test as a useful organising structure, but it needs the refinements above before it can be treated as a stable design checklist. The core three dimensions remain: temporal status, dependency, and resolution mechanism. Partial order and interval duration refine temporal status; state dependence refines dependency; and separation of execution mechanism from substantive rule clarifies resolution.

The examples do not establish which treatment is empirically correct. No universal policy, social mechanism, architecture, parameterisation, scheduler feature or implementation is approved. Each substantive interaction will require its own evidence-based specification. S10 remains strictly a scheduler-correctness test.


## 16.29 Conceptual stress test across organisational levels — 23 December 2026

The provisional simultaneous-interaction framework was examined at three organisational levels and across level boundaries. This was a conceptual examination, not empirical validation or implementation approval.

**Individual level:** Two individuals approach a scarce resource. Temporal status may be ordered, genuinely concurrent at model resolution, or unknown; attempts may overlap over an interval. Dependency is state-dependent: actions may be independent when resources are abundant and dependent when access is constrained. Candidate treatments include preserving known order, justified seeded random sequencing, joint resolution under an explicit substantive allocation rule, or representing a duration-bearing interaction such as negotiation.

**Group level:** Two groups approach a shared territory, resource or meeting place. The examination distinguishes processes within each group (individual inputs, communication, disagreement and formation of a group position) from the interaction between groups. A group must not automatically be treated as a unitary agent; apparent collective decisions may arise through different internal processes. Between-group interactions may be prolonged and overlapping rather than point events. Batch execution does not itself supply an allocation or negotiation rule.

**Population level:** Migration, diffusion and changes in population composition may emerge from many local events distributed across places and generations. These patterns should not automatically be represented as simultaneous population-wide decisions. Local processes, spatial/network dependencies and explicit higher-level transitions may coexist; any aggregate transition requires a stated justification and should not conceal the underlying mechanisms where those matter to the research question.

**Cross-level processes:** Individual actions may contribute to group states; group arrangements may alter individual opportunities; group migration, growth, dissolution and transmission may change population patterns; and population conditions may feed back into individual and group processes. Three operations must be distinguished: (1) interaction resolution, which handles dependent or concurrent actions; (2) aggregation, which maps lower-level states/actions to higher-level states/outcomes; and (3) disaggregation or feedback, through which higher-level conditions affect lower-level agents and processes. These operations may be coupled but are not interchangeable.

**Findings:** The three-dimensional framework (temporal status, dependency, resolution mechanism) remains useful across levels, but should be accompanied by explicit identification of the organisational level and participating units. Cross-level causal links, aggregation and feedback require separate representation. There is no basis for assigning one scheduler, time unit or universal resolution policy to each organisational level; organisational level and temporal process remain separate axes under V3-ARCH-TIME-001.

**Status:** Initial conceptual stress test completed. This is a provisional analytical refinement, not an exhaustive taxonomy, scientific rule, architecture decision, parameterisation or implementation approval. S10 remains strictly a scheduler-correctness test. No scheduler choice, scorecard, performance benchmark or PR merge is authorised by this discussion.


## 16.30 Conceptual examination — cross-level feedback, aggregation and emergence — 23 December 2026

The provisional interaction framework was extended to examine causal relationships across organisational levels. Three illustrative feedback patterns were considered: (1) individual contributions or actions shape a group arrangement, which changes individual incentives/opportunities and subsequent actions; (2) group movement, growth, splitting or dissolution changes population distribution/connectivity, which changes later group opportunities and trajectories; and (3) population redistribution or pressure changes individual conditions and responses, which alter group membership/organisation and contribute to later population patterns. These are conceptual examples, not claims that any particular mechanism is established or approved.

**Aggregation and emergence were distinguished.** Aggregation calculates a higher-level quantity from lower-level states (e.g. population totals, average household size, group resource totals or participation rates). Emergence concerns a pattern or property produced through interaction that may acquire causal effects of its own (e.g. persistent conventions, membership arrangements, alliances or authority structures). A proposed diagnostic question is: if a higher-level property were removed while current lower-level attributes were held fixed, could future behaviour or outcomes change? If so, the property may be causally consequential rather than merely descriptive. This is a diagnostic aid, not a universal formal definition of emergence.

Feedback may be delayed, asymmetric, reinforcing or self-correcting; it may cross more than two levels. A group arrangement can constrain individuals strongly while individual actions change the group only gradually. Population connectivity may change slowly while individual responses are rapid. Organisational level therefore does not determine process timescale or scheduler choice. Each level may contain multiple processes with different durations, frequencies and event structures, consistent with V3-ARCH-TIME-001.

A further architectural issue is causal and computational ordering: when higher-level properties are derived, when they become effective, and which lower-level processes can respond to them. Simultaneously updating mutually dependent levels without explicit semantics risks circular or order-dependent results. Future design work should distinguish upward effects, downward effects, aggregation, emergence and feedback, and specify update/observation semantics where these affect results.

**Status:** conceptual examination only. These distinctions are candidate analytical and architectural requirements for further deliberation, not an approved architecture, formal ontology, update algorithm, social mechanism or implementation. No scheduler choice, scorecard, performance benchmark or PR merge is authorised by this discussion.
\n\n## Conceptual examination — kinship, reproduction, caregiving and intergenerational transmission (23 December 2026)\n\nThis examination considers how relationships and inequalities arising within one generation may persist, change or disappear across generations. It is conceptual research, not a model specification.\n\nKeep distinct: (1) biological reproduction and descent; (2) socially recognised kinship; (3) caregiving and associated obligations; (4) transmission of resources, knowledge, relationships and social position; and (5) rules and power relations governing access, use and transfer. These processes can interact but are not interchangeable. Biological relatedness does not by itself determine co-residence, care, membership, authority, cooperation or inheritance. Socially recognised kinship may extend beyond biological descent; relatives may also compete or disagree.\n\nCaregiving can create durable obligations and relationships beyond biological parenthood, while distributing burdens and opportunities unequally. Transmission is broader than inheritance: material resources, skills, knowledge, relationships, expectations, status and authority may follow different pathways. Formal entitlement is distinct from effective control. Inheritance can reproduce accumulated advantage, but rules may also limit accumulation, distribute access or prevent positions becoming hereditary. No universal inheritance mechanism is assumed.\n\nTransmission is selective and fallible. Successors may adapt, reject, reinterpret or lose inherited practices and arrangements. Demographic change, migration, conflict, ecological change, unequal access and external disruption can alter continuity. An arrangement may persist in name while changing in practice, or disappear locally while surviving elsewhere.\n\nPower and inequality require attention to who is recognised as kin or member, who can claim resources, who decides transfer, who provides care, who benefits, and who can challenge or leave arrangements. Biological reproductive characteristics, caregiving, gender roles and political/economic authority must remain analytically distinct. Matrilineal descent, matrilocal residence, caregiving contribution and female political authority are not equivalent.\n\n**Status:** conceptual examination only. The distinctions and questions are candidates for further research and deliberation; they do not approve reproductive, gender, kinship, caregiving, inheritance, power or transmission mechanisms, nor any ontology, architecture or implementation.\n\n\n## Conceptual examination — intergroup knowledge and cultural transmission (23 December 2026)\n\nThis examination considers how knowledge, technologies, practices and social expectations originate, spread, change or disappear through interaction between groups. It distinguishes the spread of a practice from the movement or expansion of the group that originated it: practices may travel without migration, and migrants may arrive without local adoption.\n\nPotentially transmitted content includes practical knowledge, technologies, social practices, rules and expectations, beliefs and explanations, and organisational methods. Transmission pathways include observation/imitation, teaching, shared activity, exchange/contact, movement of people, and coercion or imposed change. Exposure is not adoption. Receiving groups may reject, selectively adopt, adapt, combine, misunderstand or abandon practices. Transmission, retention, adoption, adaptation, diffusion and loss are distinct processes, not a fixed sequence. Similarity does not by itself demonstrate direct transmission; independent invention is possible.\n\nFactors potentially affecting spread include perceived usefulness in local conditions, learning costs, trust and relationships, prestige, power and control, compatibility with existing arrangements, and network structure. Contact does not guarantee adoption; greater connectivity does not necessarily produce cultural uniformity. Groups may share practices while maintaining distinct identities, and the same network may support both commonality and local variation.\n\nKnowledge can redistribute power or reinforce inequality. It may be broadly shared, selectively shared, deliberately restricted, or spread beyond the control of its original holders. Effects depend on access, teaching capacity, control and benefit distribution. Intergroup transmission can change trust, exchange, dependence, bargaining, competition, conflict and alliances. Population size must be distinguished from number, frequency and quality of connections, geographical distance, mobility and concentration of specialised knowledge.\n\nTransmission can occur vertically between generations, horizontally among contemporaries, and through other relationships including non-kin teaching and intergroup contact. Knowledge retention depends on continued learning, teaching, practice and adaptation; useful knowledge is not guaranteed to persist. Evidence of an artefact or technique does not necessarily reveal who transmitted it, whether migration occurred or how recipients understood it.\n\n**Status:** conceptual examination only. The dimensions are analytical questions, not an approved list of model variables, ontology, cultural mechanism, architecture or implementation. No scheduler or PR decision is made.\n

## Conceptual examination — group identity, boundaries and belonging (23 December 2026)

This examination considers how groups are recognised, how membership and boundaries are formed or maintained, and how contact and change affect belonging. Distinguish group existence, membership, organisation and identity. Group foundations may include recognised membership, repeated relationships, shared activity, mutual obligations, rules, identity and external recognition; these need not coincide. Boundaries may be social, relational, cultural, resource-based, rule-based, authority-based or externally recognised, and may be informal/formal, flexible/rigid or issue-specific.

Membership, participation, access, obligation, influence and personal identification are distinct. People may belong to overlapping groups; membership can be disputed or partial. Group identity can support trust and collective action but also exclusion, restricted access, unequal obligations and conflict. Cohesion does not establish equality or fairness. Membership decisions may be customary, negotiated, contested or controlled by influential actors; ability to leave differs from ability to change a group internally.

Intergroup contact may produce exchange without assimilation, overlapping kinship, alliances, incorporation, shared institutions, conflict, stronger boundaries or fragmentation. Group continuity must be disaggregated into continuity of people, relationships, practices, rules/institutions, identity and external recognition. A group may persist despite turnover, or retain members while its organisation and identity change.

**Status:** conceptual examination only. These distinctions are research questions, not approved variables, group ontology, membership rule, identity mechanism, architecture or implementation. No assumption is made that groups are exclusive, nested, internally homogeneous or necessarily cohesive.

## Conceptual examination — group formation, splitting, merging and dissolution (23 December 2026)

This examination considers how groups emerge, grow, divide, combine, persist and disappear. Group formation may involve contact, association, cooperation, repeated association, recognition and organisation, but these are analytical distinctions rather than a mandatory sequence. Group formation may be gradual or rapid. Cooperation can offer resource, protection, knowledge, care, coordination and relational benefits while also imposing contribution, autonomy, conflict and obligation costs. Scarcity or environmental harshness does not have a predetermined effect: it may encourage cooperation or intensify competition and fragmentation.

Membership growth may occur through births, migration, recruitment, incorporation, alliance or recognition; numerical growth is distinct from organisational development and does not guarantee stability. Splitting may reflect resource disputes, authority, unequal benefits, competing objectives, demographic or geographic change, or voluntary decentralisation; it need not imply hostility. Merging may produce a new group, alliance, absorption or unequal incorporation. Alliances do not necessarily erase separate membership or authority. Dissolution of organisation does not imply disappearance of people, relationships, practices or identity.

Distinguish membership change, relationship change, organisational change and identity change. Group transitions may be gradual, reversible, overlapping and asynchronous. Separate initiation, trigger, transition process, completion and after-effects. Cross-level effects run between individuals, groups and populations. Evidence for group transitions is indirect; settlement patterns, material similarities, exchange and burial practices do not by themselves prove group identity or a precise transition.

**Status:** conceptual examination only. No lifecycle, transition mechanism, group ontology, parameter, architecture or implementation approved. Do not impose a universal formation-growth-maturity-decline-death sequence.


## Consolidated social-evolution research examinations — 23 December 2026

A consolidated research synthesis has been added at `docs/architecture/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_001.md`, with an accessible public explanation at `docs/public/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_EXPLAINED.md`. The examinations cover population/migration/geography/connectivity; environment/resources/risk; subsistence/technology/labour; property and access rights; norms/institutions/governance; communication and shared meaning; learning and cultural evolution; demography and generations; collective action; hierarchy and inequality; political organisation; security and warfare; disease/disasters; settlement/infrastructure; trade/money/debt; dispute resolution; social transformation; archaeological evidence/validation; and experimental design/causal interpretation.

Cross-cutting distinctions include organisational units and levels; temporal processes; contact versus exchange/adoption; aggregation versus emergence; upward effects versus downward feedback; resources versus access/control/power/authority/legitimacy; cooperation versus consensus/compliance/equality; group membership versus identity/participation/organisation; formal institutions versus practice; and persistence versus adaptation/collapse/reconstitution.

**Status:** research synthesis only. No mechanism, ontology, parameter, scheduler, architecture or implementation is approved by these examinations. The public note explicitly explains this boundary. See the two linked documents for the detailed record.
