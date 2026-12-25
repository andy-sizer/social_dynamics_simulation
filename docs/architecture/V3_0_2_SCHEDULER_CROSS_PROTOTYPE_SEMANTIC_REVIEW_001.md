# V3.0.2 Scheduler Experiment — Cross-Prototype Semantic Review and Scenario Specification

**Document ID:** V3-ARCH-SCHED-CROSS-SEM-001  
**Status:** Initial comparative specification; no benchmark harness or performance study yet  
**Date:** 23 December 2026

## 1. Purpose

All five approved scheduler prototypes now have initial implementations and passing prototype-specific contract CI. Before performance comparisons, this document identifies where their execution semantics align and where they differ. It defines candidate common workload scenarios and the limits on interpreting comparisons.

The purpose is not to force all schedulers into one artificial abstraction. A common scenario description should make inputs and intended observable behaviour comparable while allowing each scheduler to use its own public API and native execution model.

## 2. Implementations reviewed

| ID | Prototype | Core execution model | Initial verified contract CI |
|---|---|---|---|
| P1 | Fixed-step ABM | Global integer ticks; staged process calls | Run 51299682661; 12 tests |
| P2 | MASON-style event scheduler | Priority queue; one-off and recurring callbacks | Run 51302073728; 22 tests |
| P3 | SimPy-style process DES | Generator processes yielding timeouts/events | Run 51302591544; 16 tests |
| P4 | Mesa-style hybrid ABM | Recurring staged process activations and irregular events in one queue | Run 51302996892; 9 tests |
| P5 | AnyLogic-style engine hybrid | Positive-duration advancement intervals split by zero-duration events | Run 51303540191; 10 tests |

These test counts describe different contract suites and are not coverage scores or evidence of relative quality. Passing CI establishes only the checks currently implemented.

## 3. Initial semantic comparison

| Dimension | P1 fixed-step | P2 event queue | P3 process DES | P4 hybrid ABM | P5 engine hybrid |
|---|---|---|---|---|---|
| Clock representation | Integer tick | Finite integer/float | Finite integer/float | Finite integer/float | Finite integer/float |
| Main execution unit | Process step | Callback event | Generator resume | Process activation or callback | Positive-time interval or callback |
| Regular activity | Every global tick | Recurring event | Repeated timeout | Recurring process activation | Integration intervals |
| Irregular events | Not native | Native | Event/timeout waits | Native | Native |
| Same-time ordering | Stage then registration order | Priority then insertion order | Queue insertion order | Priority then insertion order | Advance interval first at boundary, then priority/insertion order for events |
| Cancellation/rescheduling | Not native | Native | Not exposed | Native for irregular events | Native for irregular events |
| Process-specific temporal rates | Not native | Recurring event intervals | Per-process timeouts | One global process step size | One global integration step |
| Inactive-period skipping | No, registered processes run each tick | Yes, between events | Yes, between resumptions | Not while recurring processes are registered | Not while time-advance processes are registered |
| Run horizon | Number of steps | Inclusive absolute horizon | Inclusive horizon or drain queue | Inclusive absolute horizon | Inclusive absolute horizon |

The matrix is descriptive of the current prototypes, not a permanent architectural assessment. In particular, P5's interval-advancement callback is not equivalent to a discrete process activation; P3's generator resumption is not the same operation as a staged ABM tick.

## 4. Semantic issues requiring explicit treatment

### 4.1 Time and resolution

P1 currently uses integer ticks. P2–P5 accept numeric model time. A common workload must state its time unit and representable resolution. Conversions from the common scenario description to a prototype's native clock must be explicit and tested; silent rounding is not acceptable.

### 4.2 Same-time events and ordering

The prototypes do not share one universal tie-breaking rule. P1 uses process stage and registration order. P2 and P4 use event priority and insertion sequence. P3 uses insertion sequence for process resumptions. P5 advances time-dependent state to a boundary before executing discrete events at that boundary.

The experiment should record actual same-time traces and verify each prototype against its documented contract. It should not assert identical event order where the implementation models intentionally differ. If a particular workload requires a common ordering, that ordering must be specified and implemented through each public API without hiding native differences.

### 4.3 Regular versus continuous activity

A fixed-step process activation, a recurring callback, a generator timeout and a positive-duration time-advance operation are different semantics. A counter-increment workload can compare discrete activations. A continuous accumulator/integrator workload can compare interval advancement only where the prototype exposes that concept. Results from these two workload families must not be combined as if they performed identical work.

### 4.4 Event cancellation and rescheduling

P2, P4 and P5 expose cancellation/rescheduling for event handles. P1 does not expose irregular event handles; P3 exposes process waits and single-fire events but not a general cancellation/rescheduling API. These capabilities should be tested in a capability-specific scenario, not emulated by polling or hidden adapter state and then reported as native support.

### 4.5 Inactive periods and multi-rate processes

P2 and P3 can naturally wait between sparse events or process resumptions. P1 advances each global tick; P4 repeats registered processes at one shared step size; P5 advances registered time-dependent processes over integration intervals. P2 supports recurring intervals and P3 supports process-local timeouts. Current P4 and P5 implementations use a single global recurring/integration step size. These differences are central observations, not defects to erase in the harness.

## 5. Candidate common scenario catalogue

Scenario definitions should specify initial time, horizon, process/event inputs, expected observable trace and completion conditions. Each prototype adapter must use only the prototype's public interface. Unsupported capabilities must be recorded as unsupported, not silently simulated by the harness.

| Scenario | Workload | Main observation | Native coverage |
|---|---|---|---|
| S1 Regular discrete activity | One or more processes activate at a fixed interval and append a trace record | Activation times, counts, ordering, clock progression | P1–P4; P5 only via discrete callbacks or a separately labelled interval variant |
| S2 Regular interval advancement | A state accumulator advances over positive-duration intervals | Interval boundaries, total elapsed time, accumulated result | P5 native; other prototypes only through explicitly labelled alternative semantics |
| S3 Sparse irregular events | A small set of events occurs over a long horizon | Event order, idle-time advancement, executed-work count | P2, P3, P4, P5; P1 not native |
| S4 Mixed regular and irregular activity | Regular activity and irregular events share one timeline | Interleaving, same-time behaviour and output trace | P2–P5 with native mappings; P1 lacks native irregular events |
| S5 Same-time ordering | Multiple events/process activations share timestamps with distinct/equal priorities | Exact observed order and contract conformance | All, but ordering rules differ and must be reported |
| S6 Cancellation and rescheduling | Schedule, cancel and move pending events | Handle validity, stale-event suppression, final trace | P2, P4, P5 native; P1 unsupported; P3 general cancellation unsupported |
| S7 Multiple temporal rates | Two recurring processes operate at different intervals | Activation times, work counts and idle periods | P2 and P3 native; P1, P4 and P5 require labelled adaptations or are unsupported |
| S8 Long inactive interval | Sparse activity separated by a long period with no scheduled work | Clock progression, callbacks/resumptions, work performed during idle period | P2/P3 native; P1/P4/P5 behaviour depends on registered recurring processes |

This catalogue is a proposed common scenario specification, not a final benchmark suite. Workload sizes, repetitions and performance measurements are not yet set.

## 6. Proposed neutral trace schema

A common result record may contain:

- scenario identifier;
- prototype identifier and implementation revision;
- logical process/event identifier;
- record kind (activation, callback, interval start/end, event delivery, completion);
- scheduled model time, where applicable;
- actual execution model time;
- deterministic sequence number within the captured trace;
- payload or state observation needed by the scenario;
- status or exception outcome.

Adapters must not inspect private scheduler internals. They should construct trace records from public callbacks, process code and public clock values. If a field is not meaningful for a prototype, it should be null or explicitly marked not applicable rather than inferred.

## 7. Correctness-first comparison procedure

1. Freeze each prototype revision used in a test run and record its commit.
2. Define a scenario once in a scheduler-neutral specification: inputs, time unit, horizon, intended behaviour and expected observations.
3. Implement a thin adapter for each supported prototype using only its public API.
4. Run deterministic trace tests and compare against scenario-specific expected results.
5. Record unsupported capabilities and semantic deviations explicitly.
6. Investigate anomalies and correct implementation defects before performance runs.
7. Only after correctness review, execute comparable performance workloads and preserve raw measurements, environment details and repetitions.

The adapters and scenario specifications must not implement scheduler behaviour on behalf of a prototype. Any translation that changes the process semantics must be labelled and excluded from direct equivalence claims.

## 8. What is not yet decided

No performance scorecard, weighting, threshold, ranking or preferred scheduler is selected. No benchmark workload sizes or repetition counts are fixed here. No scheduler is approved for production adoption. No social mechanisms, demographic assumptions or historical simulation rules are introduced.

## 9. Next work

The next step is to create the neutral scenario specification and thin per-prototype adapters for the scenarios that can be represented faithfully. Before doing so, inspect each prototype for correctness edge cases and ensure the public API semantics are accurately captured. Performance benchmarking follows only after scenario-level correctness is established.
