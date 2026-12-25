# V3.0.2 Scheduler Prototype 1 — Fixed-Step ABM

**Document ID:** V3-ARCH-SCHED-P1-001  
**Status:** Initial implementation; experimental baseline  
**Branch:** \`v3.0.2-fixed-step-abm-prototype\`  
**Date:** 23 December 2026

## Purpose

Prototype 1 is the conventional fixed-step agent-based modelling scheduler. It provides a reference against which later event-driven and hybrid prototypes can be compared. It is scheduler infrastructure only: it does not introduce social agents, group formation, demographic rules, environmental mechanisms or other substantive model behaviour.

## Implementation

The Python implementation is \`implementations/python/src/fixed_step_abm.py\`.

- One global integer clock starts at tick zero.
- Each registered process executes once during every global tick.
- A process call at tick t represents activity during the interval [t, t+1).
- Processes are ordered first by integer stage, then by registration order within that stage.
- The process interface is a non-empty unique name, integer stage and step(context) method.
- The context exposes the current tick and step index.
- Calls to run(steps) can be continued; the clock is not reset.
- Registration closes when the first run call begins, including a zero-step run.
- A process exception marks the scheduler failed. The current tick may have been partly executed, so automatic retry is disallowed to avoid silently repeating side effects.

This is a deterministic staged-activation baseline. It does not yet model stochastic activation, asynchronous processes, irregular events, cancellation, multiple clocks or continuous time.

## Initial contract tests

Tests are in \`implementations/python/tests/test_fixed_step_abm.py\`. They cover stage and registration-order determinism, one invocation per process per tick, continuation across run calls, invalid step counts, zero-step and registration-freeze semantics, duplicate names, malformed process contracts, registration after execution begins, and fail-stop behaviour after a process exception.

The test suite is a contract baseline, not a final evaluation framework. Additional tests may be added as implementation is reviewed.

## Experimental limitations and questions

- Stage ordering is explicit and deterministic, but its suitability for later SDS process definitions remains to be assessed.
- All registered processes run on every tick; inactive processes cannot be skipped.
- A process failure can leave side effects from earlier processes in the same tick. The scheduler prevents replay but does not roll back those effects.
- The clock is integer and global. No conclusion is drawn about its adequacy for all future process timescales.
- Performance has not yet been measured. No comparison with other prototypes is possible.

## Status

Prototype 1 implementation and its initial contract suite are complete. Independent GitHub Actions verification has passed for formatting, lint, contract tests, compilation and the repository Python CI. This establishes engineering readiness for review, not scientific validity or a performance result. No scheduler-selection recommendation is made.


## Verification update — 23 December 2026

GitHub Actions workflow `V3 Fixed-Step ABM Prototype CI`, run `51299682661`, completed successfully. The formatting/lint, contract-test and compile steps all passed. The contract test module contains 12 collected test cases (including parameterised invalid-input cases). This is automated engineering verification only; it is not a scheduler performance result or evidence of scientific validity.
