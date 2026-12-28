# V3 Deterministic Multi-Step Scenario Runner 001

**Document ID:** V3-SCENARIO-RUNNER-001  
**Version:** 0.3  
**Date:** 29 December 2026  
**Status:** IMPLEMENTED PROTOTYPE; CI VERIFIED  
**Project:** Social Dynamics Simulation V3

## Purpose

Provide a reproducible multi-boundary scenario execution contract for the existing deterministic valley/storm runtime. The runner is orchestration only: the existing `TerrainEnvironmentSimulation` and its `SchedulerRuntime` remain the sole owners of execution, process activation and simulation time.

## Contract

- `DeterministicScenarioPlan` declares strictly increasing positive exclusive tick boundaries, a bounded unsigned 128-bit RNG seed, runoff-routing options and a history limit.
- Invalid or contradictory configuration is rejected before a run is created.
- `run_deterministic_demo_scenario` creates and starts one runtime-owned demo run, advances it sequentially to each planned boundary, and captures the coherent immutable observation at each boundary.
- `ScenarioFrame` ties its declared boundary to the runtime snapshot tick.
- `ScenarioResult` preserves the run identity, plan, ordered frames and final observation.
- Typed event/process history is read from the runtime recorder. The runner does not manufacture events, infer process activity or introduce a second clock.
- If the requested history limit would truncate the scenario's complete history, the runner fails explicitly rather than returning a silently incomplete timeline.

## Time and ordering

A target tick is an exclusive state boundary. Advancing to boundary `T` executes fixed-step activations for intervals ending at `T`; process activation observations are anchored at their interval-start ticks. A discrete lifecycle event due at tick `t` is recorded before the process observation for interval `[t,t+1)`. Boundary snapshots are anchored at `T`.

## Validation scope

The test suite covers configuration rejection, strictly ordered boundaries, frame/run/tick identity, lifecycle event ordering, repeated-run observation equivalence after normalising run IDs, supplied-runtime use, frame consistency and explicit history-truncation rejection.

This is a deterministic demonstration scenario, not a general scenario DSL, arbitrary-world loader, event-plan editor, hydrology validation or scheduler-transfer proof. The storm plan remains a fixed demo fixture. Production scheduler compatibility `mason_event -> fixed_step` remains `NOT_ASSESSED`.

## Next work

1. Add a local client adapter that issues explicit start/pause/resume/advance/reset commands only through the runtime facade and displays authoritative returned observations; playback controls must not be confused with live run control.
2. Extend terrain/environment mechanisms in separate testable increments (including river response, flood evolution and additional hazard/event types) before considering settlement/social layers.

## Verification

The full Python CI workflow passed on task-branch commit `051bc3be501627e8324ef3c6794a038f673d096a` (run `52388195338`): 1,317 tests passed, with 100.00% line and branch coverage reported. Python Code Quality passed on the same commit (run `52388195154`), including Ruff lint and formatting. The task was merged into `v3.0.4` at `22f5d9ee808ba169b64c433de91e2d6bb8431a7c`; integration workflows Python CI (`52388895875`), Python Code Quality (`52388895597`), V3 Python Prototype CI (`52388895611`) and H0 CI (`52388895615`) all passed. A formatting failure from an earlier task-branch commit was corrected before successful verification.
