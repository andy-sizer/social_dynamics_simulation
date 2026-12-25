# V3.0.2 Time-Advancement Implementation Comparison 001

**Document ID:** V3-ARCH-IMPL-REVIEW-001  
**Project:** Social Dynamics Simulation  
**Status:** Comparative implementation study; recommendations for deliberation, not an approved scheduler design  
**Date:** 23 December 2026  
**Scope:** Fixed-step, event-driven and hybrid time advancement in selected simulation implementations

## 1. Purpose

This study complements the conceptual and literature review in `V3_0_2_MULTILEVEL_MULTITIMESCALE_COMPARATIVE_REVIEW_001.md`. It examines how selected simulation systems implement time advancement and scheduling in practice, focusing on execution semantics, event ordering, cancellation, recurring work, reproducibility and performance.

The study is an implementation-pattern comparison, not a source-code audit of every internal data structure, nor a benchmark of the frameworks on SDS workloads. Published framework documentation and executable tutorials are the primary evidence. Framework versions and API maturity must be checked again before any implementation is adopted.

## 2. Executive findings

1. Fixed-step, event-driven and hybrid are not mutually exclusive model ontologies. A recurring step can itself be represented as a scheduled event, while event-driven actions can occur between regular updates.
2. Mesa provides a particularly relevant Python ABM example: a recurring model step and an event queue coexist in one model. Its tutorial explicitly benchmarks tick-based and event-based alternatives.
3. AnyLogic illustrates a more elaborate hybrid engine: time steps advance the clock and solve continuous equations; event steps execute discrete state changes without elapsed model time. This is more than a simple ABM tick plus occasional callback.
4. MASON illustrates why equal-time ordering must be explicit. Its scheduler supports event ordering, but warns that equal-time/equal-order events may be randomly ordered because the underlying priority queue is not stable.
5. SimPy is a clear pure discrete-event reference: generator-based processes suspend until events or timeouts and the environment advances to the next scheduled event. It is not a natural substitute for a regular synchronous ABM when nearly all agents need to update each period.
6. The performance benefit of event scheduling depends on how much polling or repeated work it removes. Mesa's own example shows a small gain in one case and no gain at a larger scale where movement and contact checks dominate.
7. For SDS, the most reusable pattern is likely a deliberately modest hybrid: regular process schedules where synchronous population-wide or periodic assessment is justified, plus explicit events for sparse, irregular transitions. This is a candidate pattern only, not a scheduler selection.

## 3. Implementations examined

### 3.1 Mesa — fixed-step and event-driven execution combined

**Implementation pattern.** Mesa's Model owns the time-advancement API. Its ordinary `step()` method is scheduled as a recurring event, by default once per time unit. The event API supports one-off events, recurring schedules, absolute and relative times, priorities, cancellation and event chaining. A model can therefore use a regular ABM step while also scheduling events at arbitrary model times.

The official hybrid tutorial builds a spatial epidemic model. Agent movement, infection checks and data collection occur each tick; recovery is scheduled once at the expected recovery time. The same tutorial presents a pure event-driven queueing example and contrasts both styles.

**Ordering semantics.** The tutorial states that time is ordered first and priority second. The recurring model step has high priority, so a default-priority event at the same timestamp executes after that step. This is a concrete and understandable policy, but SDS would need its own domain-neutral ordering contract rather than adopting Mesa's priority labels without review.

**Cancellation and dynamic events.** The tutorial retains the event handle and cancels recovery if an agent dies before the scheduled recovery. Event handlers can schedule follow-up events. This is directly relevant to lifecycle changes that invalidate previously scheduled actions.

**Performance evidence.** Mesa's tutorial benchmarks tick-based and event-based recovery using the same seeds across runs. It reports approximately 1.10x event-based speedup for its small example and 0.96x for its larger example. The tutorial explains why: movement and infection checks still run each tick, event objects and heap operations have overhead, and an optimised tick model could restrict iteration to active agents. These are tutorial-specific results, not general performance claims.

**Strengths for SDS:** Python-native; close to ABM practice; demonstrates a low-friction hybrid; explicit priorities and cancellation; includes a comparative benchmark.

**Limitations / cautions:** The simple hybrid example still assumes a global unit tick. It does not by itself solve multiple process-specific time resolutions, cross-level aggregation, overlapping generations or long-horizon archaeological observation. Mesa's tutorial API is on a 4.0 prerelease documentation line at the time reviewed; API stability must be checked before relying on it.

### 3.2 AnyLogic — engine-level hybrid time and event processing

**Implementation pattern.** AnyLogic describes execution as alternating time steps and event steps. During a time step, the model clock advances, active continuous equations are numerically solved, and expected changes are tested. During an event step, no model time elapses; discrete actions execute and may change state, cancel scheduled events or add new events.

If no current event exists, the engine advances to the next event time. Multiple events at the same time are processed sequentially. The documentation explicitly recognises that interdependent simultaneous events are interleaved.

**Agent synchronisation.** AnyLogic supports synchronous, asynchronous and mixed agent-based modelling. Synchronous agents act at regular intervals; asynchronous processes can schedule events at arbitrary times. The documentation notes that asynchronous execution avoids empty steps, but synchronised updates can be appropriate when decisions are naturally made at regular intervals. Agent synchronisation can coexist with event scheduling.

**Strengths for SDS:** Clear separation between elapsed time and zero-duration event execution; explicit support for mixed synchronisation; handles continuous processes as well as discrete events; useful model for thinking about event interleaving and current/pending event states.

**Limitations / cautions:** AnyLogic is a commercial Java-based platform and its engine architecture is not a drop-in Python design. Its continuous-equation solver and graphical modelling facilities may be unnecessary for an initial SDS scheduler. Its documentation is useful as an architectural precedent, not evidence that SDS needs continuous-time differential equations.

### 3.3 MASON — priority queue with explicit ordering and recurring events

**Implementation pattern.** MASON's `Schedule` is a scheduling queue for future `Steppable` events. It supports one-time and repeating events, cancellation of repeats through a `Stoppable`, and advancing the clock to the minimum scheduled time. When the scheduler is pulsed, it moves to the earliest scheduled time and executes events at that time.

**Ordering semantics.** Events at a timestamp can have integer ordering values; lower values execute first. The documentation warns that events sharing both timestamp and ordering may execute in random order because the binary heap is not stable. It explicitly cautions that disabling shuffling does not guarantee submission order. This is a critical implementation lesson: a priority queue alone does not guarantee deterministic tie-breaking.

**Strengths for SDS:** Mature ABM scheduling precedent; recurring and one-off actions; explicit event ordering; clear treatment of cancellation; useful warning about unstable ties.

**Limitations / cautions:** Java implementation; scheduler API and semantics need translation rather than copying. Random tie ordering may be acceptable in some experiments, but SDS must make such randomness explicit, seeded and auditable if it is ever allowed. It should not arise accidentally from a heap implementation.

### 3.4 SimPy — pure discrete-event process execution

**Implementation pattern.** SimPy is a process-based discrete-event framework. Processes are Python generator functions that yield events such as timeouts or resource events. The environment dispatches events and advances simulated time to the next event. Runs can execute as fast as possible, in real time or under manual stepping.

**Strengths for SDS:** Native Python; compact process-oriented representation; clear reference implementation for event queues, waiting, resource contention and sparse event sequences.

**Limitations / cautions:** SimPy is not an ABM scheduler by default. Its own documentation describes fixed-step simulation with little process interaction or shared-resource contention as a case where SimPy may be unnecessary or excessive. If SDS used it as the whole scheduler, regular population-wide social processes might become awkward or be represented as repeated timeout processes.

### 3.5 Conventional fixed-step ABM — regular global or process-wide activation

**Implementation pattern.** In a conventional fixed-step ABM, the model advances by a fixed increment and activates all agents, selected agent classes, or defined stages on each step. Mesa's AgentSet API documents sequential, shuffled, multi-stage and by-type activation patterns. This shows that fixed-step execution need not mean one undifferentiated loop: the model can define ordered stages and activation subsets.

**Strengths for SDS:** Transparent and easy to inspect; straightforward annual, seasonal or other periodic processes; natural for synchronous decisions; simple baseline for regression and reproducibility tests.

**Limitations / cautions:** Repeatedly checks inactive entities unless activation is narrowed; a single global tick may force processes with very different temporal characteristics into an artificial common cadence; step order can introduce synchrony or causal artefacts.

## 4. Comparative matrix

| Dimension | Fixed-step ABM | Pure event-driven | Hybrid |
|---|---|---|---|
| Clock advancement | Fixed increments | Jump to next scheduled event | Fixed/process-periodic updates plus event-time advances |
| Agent activation | Periodic, often broad | Only scheduled processes execute | Periodic activation where justified; sparse events otherwise |
| Dormant entities | May be polled repeatedly | Can remain inactive | Can remain inactive between relevant scheduled work |
| Regular population processes | Straightforward | Must be represented as recurring events | Straightforward through recurring schedules |
| Irregular transitions | Checked/polled or approximated at step boundaries | Natural fit | Natural fit |
| Same-time ordering | Usually stage/order within a tick | Requires explicit tie policy | Requires explicit policy across periodic and event work |
| Cancellation/rescheduling | Often represented by state flags/counters | Central scheduler concern | Central scheduler concern for event-managed processes |
| Temporal resolution | Constrained by step size | Event timestamps can be finer | Different process schedules can coexist, but coupling needs rules |
| Reproducibility risks | Activation order and RNG use | Equal-time ties and queue semantics | Both sets of risks, plus interactions at boundaries |
| Main performance risk | Empty/redundant polling | Queue and event-object overhead; many events | Complexity and overhead if hybridisation is indiscriminate |
| Best use | Dense, regular activity | Sparse, irregular activity | Models containing both kinds of process |

## 5. Implementation lessons for SDS

### 5.1 Separate three kinds of time

The prior architecture review's distinction remains essential:

- **Process time:** the time semantics of the phenomenon being represented.
- **Scheduler time:** when the implementation executes code.
- **Observation time:** when data are sampled, aggregated or reported.

A yearly population statistic need not imply that all individual and group processes update annually. Likewise, a group may persist across many observations while individual events occur between them.

### 5.2 Treat event ordering as a scientific and engineering contract

The scheduler must not rely on incidental container ordering. It should define:
- a canonical timestamp representation and precision;
- a documented ordering key for events at the same time;
- whether same-time events are sequential, grouped into phases, or resolved through seeded random order;
- how newly scheduled same-time events are handled;
- whether events can be cancelled, superseded or invalidated;
- how event histories are replayed and audited.

The choice can affect model outcomes. It must be visible in configuration and diagnostics, not buried in a heap implementation.

### 5.3 Avoid turning every state change into an event

Event-driven execution is not automatically more realistic or faster. Processes that require frequent interaction or broad reassessment may be simpler and more efficient in a regular update stage. Events are most valuable when the timing is genuinely irregular or when they replace expensive repeated polling.

### 5.4 Preserve a fixed-step reference implementation

Even if a hybrid design is later selected, a small fixed-step reference scheduler or reference execution mode may be valuable for controlled comparisons. It can help detect whether event-based optimisation changes outcomes, provided the two modes implement equivalent process semantics and use carefully controlled random streams.

### 5.5 Keep observation and output schedules independent

Data collection, summaries and archaeological-style time-window aggregation should not be forced to occur only when model state changes. Observation schedules may be periodic or event-triggered, but must not alter model state merely by observing it.

## 6. SDS-specific evaluation criteria

Any candidate scheduler design should be tested against representative process patterns without approving those processes as scientific mechanisms:

1. **Regular activity:** many agents perform a periodic assessment or interaction.
2. **Sparse individual event:** an individual changes state at a known future time.
3. **Invalidated event:** the individual or relevant condition changes before the event is due.
4. **Group-level event:** a group-level transition occurs while member-level activity continues.
5. **Simultaneous events:** several events share a timestamp and may affect one another.
6. **Multi-rate processes:** individual, group, population and environmental processes use distinct schedules.
7. **Long inactive interval:** the system contains long periods with few events.
8. **Observation-only process:** outputs are sampled at a coarser interval without changing state.
9. **Checkpoint/restart:** the event queue, random streams and model state are restored without changing subsequent results.
10. **Long-horizon run:** numerical precision, event accumulation, queue growth and output volume are assessed over long simulated durations.

Performance comparisons should report event density, number of active entities, queue size, event insertion/cancellation rates, number of periodic activations, runtime, memory use and output overhead. Compare identical semantics and seed policies; do not infer scheduler superiority from unlike models.

## 7. Provisional assessment

The implementations support continued examination of a hybrid approach. Mesa is the most immediately relevant practical precedent for a Python ABM because it combines a regular model step with an event queue and includes a benchmark. AnyLogic provides the richest conceptual precedent for separating time advancement from zero-duration event execution and mixing synchronous with asynchronous agents. MASON contributes important lessons about priority and nondeterministic tie-breaking. SimPy is a useful pure event-driven comparator rather than an obvious whole-model foundation.

No implementation should be copied wholesale. The study does not yet justify a scheduler API, numeric time representation, event ontology, update phases, tie-breaking rule, or performance optimisation strategy.

## 8. Questions for deliberation

1. Should SDS's hybrid design be a regular reference cadence plus event queue, or should process-specific periodic schedules be first-class from the outset?
2. Should time remain integer-valued for the initial social-evolution model, or is there a demonstrated need for sub-tick timestamps?
3. Should simultaneous events be processed in explicit phases, by a stable deterministic sequence, or by seeded random order in specifically justified cases?
4. Should a fixed-step reference mode be retained as a permanent validation tool?
5. What event cancellation and invalidation semantics are required when entities die, move, leave a group or have their future state changed?
6. Which performance thresholds justify replacing polling with event scheduling or introducing multi-rate updates?

## 9. Scope and status

This report is a comparative implementation study under V3-ARCH-TIME-001. It does not select or approve a scheduler. It does not approve demographic, reproductive, gender, cultural, ecological, economic, political or institutional mechanisms. It does not define a historical replay, start date or duration. No code or model behaviour is changed by this report.

**Status:** Implementation-pattern comparison completed at an initial level. User deliberation remains the next gate before a detailed scheduler design is drafted.

## 10. References

- Mesa documentation, *Hybrid ABM-DEVS Models with Mesa*: https://mesa.readthedocs.io/latest/tutorials/12_hybrid_abm_devs.html
- Mesa documentation, *Discrete Event Simulation with Mesa*: https://mesa.readthedocs.io/latest/tutorials/11_discrete_event_simulation.html
- Mesa documentation, *Overview*: https://mesa.readthedocs.io/stable/overview.html
- MASON, `sim.engine.Schedule` API documentation: https://people.cs.gmu.edu/~eclab/projects/mason/classdocs.22/sim/engine/Schedule.html
- AnyLogic Help, *Event processing at the simulation engine*: https://www.anylogic.help/online/anylogic/logic/event-processing.html
- AnyLogic Help, *Agent synchronization*: https://www.anylogic.help/anylogic/agentbased/synchronization.html
- SimPy documentation, *Overview*: https://simpy.readthedocs.io/en/latest/
