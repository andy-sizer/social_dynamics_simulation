# V3.0.2 Scheduler Prototype 5 — AnyLogic-Style Engine-Level Hybrid

**Document ID:** V3-ARCH-SCHED-P5-001  
**Status:** Initial implementation; experimental prototype  
**Branch:** v3.0.2-anylogic-engine-hybrid-prototype  
**Date:** 23 December 2026

## Purpose

Prototype 5 explores an engine-level hybrid approach that distinguishes positive-duration time advancement from zero-duration discrete event execution. It is an independent Python prototype inspired by this modelling pattern, not a reproduction of AnyLogic or a dependency on its commercial engine.

## Initial semantics

- A configurable positive integration interval establishes a time-advance grid.
- Registered time-advance processes receive each positive interval between integration boundaries and discrete event times.
- Discrete events execute at exact model times without advancing time.
- Event times can split an integration interval.
- At a shared integration boundary, time-advance processes run first, then discrete events.
- Discrete events are ordered by time, priority and insertion sequence; they can be cancelled or rescheduled.
- The initial implementation is synchronous and deterministic. It does not implement concurrent/asynchronous process execution.

## Implementation and tests

Implementation: implementations/python/src/engine_hybrid.py.  
Tests: implementations/python/tests/test_engine_hybrid.py.

The initial tests cover time-advance intervals, event-driven interval splitting, same-time priority ordering, zero-duration events, cancellation/rescheduling, registration closure, invalid inputs and fail-stop behaviour.

## Limitations

- The integration grid and event times use one numeric clock.
- Time-advance processes are called synchronously and in registration order.
- There is no numerical differential-equation solver, adaptive integration, concurrency, asynchronous agents, stochastic activation or checkpointing.
- No performance result or scheduler-selection conclusion is reported.

## Status

Initial implementation and contract tests committed. Automated CI and independent review are pending. No conclusion about relative scheduler quality is drawn.


## Verification and semantic refinement — 23 December 2026

The first CI run exposed a queue-entry unpacking error in discrete-event execution. It was corrected and CI rerun. GitHub Actions run **51303540191** completed successfully: Ruff lint passed, all **10 contract tests passed**, and source/test compilation passed. An additional guard prevents a time-advance process from scheduling an event earlier than the endpoint of the interval currently being advanced, avoiding retroactive event execution. This is initial engineering verification only, not performance or scientific validation.
