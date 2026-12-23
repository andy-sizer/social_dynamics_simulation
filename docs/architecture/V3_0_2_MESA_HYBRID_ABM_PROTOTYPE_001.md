# V3.0.2 Scheduler Prototype 4 — Mesa-Style Hybrid ABM

**Document ID:** V3-ARCH-SCHED-P4-001  
**Status:** Initial implementation; experimental prototype  
**Branch:** v3.0.2-mesa-hybrid-abm-prototype  
**Date:** 23 December 2026

## Purpose

Prototype 4 combines recurring staged ABM process activation with irregular one-off events in a shared deterministic event queue. It is inspired by Mesa's combination of model/agent stepping and scheduled events, but is an independent implementation.

## Initial semantics

- Finite numeric model time starts at zero.
- Registered ABM processes activate at the current time and recur at a fixed positive step size.
- Process activation order uses integer stage, then registration order.
- Irregular one-off events can be scheduled, cancelled or rescheduled.
- Process activations and irregular events share a queue ordered by time, priority and insertion sequence.
- run_until(t) is inclusive and advances the clock to t.
- Process or event callback failure is fail-stop.

## Implementation and tests

Implementation: implementations/python/src/hybrid_abm.py.  
Tests: implementations/python/tests/test_hybrid_abm.py.

Tests cover recurring staged activation, interleaving regular and irregular events, event priority and insertion ordering, cancellation/rescheduling, registration closure, invalid step size/time/priority, fail-stop behaviour and scheduler-scoped handles.

## Limitations

- Process activations use one common fixed interval; process-specific rates are not implemented.
- Only one-off irregular events are provided; no recurring event API is included in this first prototype.
- The model uses a single numeric clock and no continuous-process solver.
- No stochastic activation, concurrency, checkpointing or persistence is included.
- No performance result or scheduler-selection conclusion is reported.

## Status

Initial implementation and contract tests committed. Automated CI and independent review are pending. No conclusion about relative scheduler quality is drawn.


## CI verification — 23 December 2026

GitHub Actions run **51302996892** completed successfully. Ruff lint passed, all **9 contract tests passed**, and source/test compilation passed. This is initial automated engineering verification only; it is not a performance result, external review or scientific validation.
