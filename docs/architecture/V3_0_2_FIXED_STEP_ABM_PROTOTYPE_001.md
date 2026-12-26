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


### Fixed-step scheduler checkpoint support — 26 December 2026

The fixed-step scheduler is now the first production prototype with an explicit checkpoint protocol:
- `FixedStepABM` exports/restores its tick, started state, registration order and process identities.
- Every registered process must provide a stable `checkpoint_process_id`, `checkpoint_state_schema_version`, `export_checkpoint_state()` and `restore_checkpoint_state(payload)`. Missing process codecs fail closed as unsupported.
- The fixed-step backend rebuilds process objects from the restored model state using its process provider, then imports scheduler/process continuation state without stepping or invoking model callbacks. The provider must be a pure reconstruction factory; runtime checks that it does not consume RNG state.
- A split-run equivalence test compares uninterrupted execution with checkpoint/restore/continue and reaches the same model count and tick.

Verification on implementation commit `cc387561c26b67298d732b79d005bdd6c8544c55`:
- Python CI: **864 passed in 33.56s**, compileall passed, and the configured coverage gate reported 100.00% line and branch coverage for its configured targets (not a claim of 100% coverage for checkpoint modules).
- Python Code Quality/Ruff passed.
- V3 Fixed-Step ABM Prototype CI passed (lint, formatting, tests and compile).

The other four production schedulers (MASON event, Mesa hybrid, engine hybrid and SimPy process DES) remain checkpoint-disabled pending their own explicit event/process continuation codecs. Producer cursors and external-input cursors remain empty until those integrations are attached.
