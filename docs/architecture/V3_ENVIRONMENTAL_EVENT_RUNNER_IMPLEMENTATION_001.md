# V3 Environmental Event Runner — Implementation Record 001

**Document ID:** V3-ENV-EVENT-RUNNER-001  
**Version:** 0.1  
**Date:** 2 January 2027  
**Status:** Initial orchestration contract implemented; runtime adapters and end-to-end environmental execution remain in progress  
**Integration branch:** `v3.0.8`  
**Development branch:** `v3.0.8-development`

## 1. Purpose

Provide a general, reproducible execution path for environmental events without requiring a user to construct a special-purpose scenario runner for each hazard. The runner must eventually support:

- one environmental event in isolation;
- multiple events active at the same time;
- distinct events in sequence;
- overlapping events with different start/end times;
- event-specific process adapters using the existing scheduler/runtime;
- deterministic replay, observation, diagnostics and checkpoint/restart;
- execution without requiring the full social/demographic simulation.

The orchestration layer must not own a second clock, duplicate process equations, or silently combine effects additively where physical interactions require coupled processes.

## 2. Existing capability and gap

The existing `experiments/terrain_environment_scenario_runner.py` runs a deterministic, predefined terrain/storm demonstration through `TerrainEnvironmentSimulation`. It is useful as a regression fixture but is not a general environmental-event runner: the scenario construction, lifecycle and process composition are fixed to that demonstration.

The scheduler runtime already owns run lifecycle, integer-tick advancement, RNG provenance and history. Storm lifecycle events have a portable scheduler adapter. Terrain/environment processes and rainfall/river/floodplain coupling exist, but there is not yet a common scenario-level interface that composes these mechanisms into arbitrary standalone, concurrent and sequential event runs.

## 3. Initial implementation

Added `experiments/environment_event_runner.py` with:

- `EnvironmentalEvent`: stable event ID/type, absolute non-negative integer tick and canonical JSON payload;
- `EnvironmentalEventPlan`: non-empty event set, unique IDs, exclusive run horizon and explicit single/concurrent/sequential mode;
- `EnvironmentalEventBackend`: protocol boundary for scheduling events, starting a runtime, advancing to an exclusive tick and observing state;
- `EnvironmentalEventRunner`: stable same-tick event ordering, schedule-before-start behaviour, advancement to post-event boundaries and immutable result/frame records.

The runner is intentionally backend-neutral. It does not claim that storm, rainfall, flood, wave or other event types are already connected to this interface. The existing runtime remains authoritative for time advancement and event dispatch.

## 4. Tick and ordering contract

All event times are absolute integer model ticks. The plan horizon is exclusive. An event at tick `t` must be dispatched during advancement to at least `t + 1`; the runner records an observation at that post-event boundary. Multiple events at one tick are scheduled in deterministic `(tick, event_id)` order. Distinct-tick sequential events are advanced in increasing boundary order.

This first contract is deliberately aligned with the existing runtime's exclusive-horizon convention. Adapter tests must prove exact dispatch behaviour against the real runtime before the contract is treated as integrated.

## 5. Current verification status

A focused test module has been added for:

- event identity/time and portable payload validation;
- unique event IDs and exclusive horizon validation;
- single, concurrent and sequential plan distinctions;
- stable same-tick scheduling;
- event-boundary observations and final-horizon advancement;
- rejection of an object that does not implement the backend protocol.

GitHub Actions Python CI and Python Code Quality were triggered by the implementation commits. Their results must be checked against the exact tested commit before this increment is described as verified. No local test result is claimed in this record.

## 6. Required next implementation increments

1. **Runtime backend adapter:** implement a concrete adapter that creates a scheduler-runtime run, registers portable event callbacks before start, advances via the runtime's exclusive tick API, and returns detached observations.
2. **Generic event registration:** replace storm-specific orchestration assumptions with a registry of event-type adapters. Each adapter must validate its payload, register its process/event callbacks and declare required capabilities.
3. **Process composition:** allow event plans to activate and deactivate process instances, not merely dispatch labels. Define dependency ordering and same-tick causal ordering.
4. **Standalone event scenarios:** run at least one storm-only scenario and one flood/runoff scenario through the same public runner.
5. **Concurrent scenarios:** run storm rainfall with a second compatible environmental process and demonstrate an actual coupled interaction, not merely two independent effects added together.
6. **Sequential scenarios:** run an event followed by a later event against the state left by the first event.
7. **Diagnostics and accounting:** publish per-process outputs, water/energy accounting where applicable, event traces, provenance and machine-readable result manifests.
8. **Checkpoint/restart:** prove that event queue, process state, RNG and event history continue equivalently after checkpoint restoration.
9. **User-facing execution:** provide a documented command/API and scenario examples so users can run individual and combined environmental events without writing Python integration code.
10. **Validation separation:** distinguish synthetic software-invariant tests from calibration and independent empirical validation (Haiyan, Mangkhut and observed discharge/flood evidence).

## 7. Acceptance criteria

The runner is not complete until a user can select or supply an event scenario, execute one or more event types alone or together, inspect the resulting timeline and diagnostics, and reproduce the run from its configuration and seed. Tests must demonstrate correct temporal ordering, coupled process behaviour, conservation/accounting invariants, failure handling and checkpoint/restart continuity. Empirical validation claims require separate evidence and must not be inferred from successful software tests.

## 8. Scope control

This work is an environmental execution foundation, not a commitment to implement complete physical models for every hazard family in one increment. Storms, floods, drought, waves/coastal processes, volcanic processes and other hazards can be added through explicit adapters in staged work. Each process must state its physical simplifications and validation status.
