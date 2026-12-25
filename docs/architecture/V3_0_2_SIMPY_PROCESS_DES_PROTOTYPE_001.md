# V3.0.2 Scheduler Prototype 3 — SimPy-Style Process-Based DES

**Document ID:** V3-ARCH-SCHED-P3-001  
**Status:** Runtime-integrated experimental prototype; ready for review  
**Branch:** v3.0.2-simpy-runtime-adapter  
**Date:** 25 December 2026

## Purpose

Prototype 3 explores process-based discrete-event simulation. Processes are Python generators that suspend by yielding timeouts or events and resume when the yielded condition is satisfied. The implementation is independently inspectable and does not depend on the SimPy package.

## Initial semantics

- Finite integer or floating-point model time starts at zero.
- A process is a generator and is initially scheduled at the current time.
- Processes may yield a non-negative timeout or an event.
- Timeout delays advance process-local waiting time; zero delay resumes at the same model time.
- Events are single-fire and resume waiting processes at the current model time, passing the event value into the generator.
- Same-time process resumptions are ordered by insertion sequence.
- run(until=t) includes events at t, then advances the environment clock to t; run() drains the queue.
- Invalid yielded objects, cross-environment events and process exceptions fail the environment.

## Runtime integration

The new simpy_process_scheduler_adapter.py adapts the process environment to the common SchedulerBackend contract in scheduler_runtime.py.

- Registry identifier: simpy_process.
- Run-time selection works through SchedulerRegistry and SchedulerRuntime.
- Each run receives an independent Environment instance.
- The application supplies a process provider that maps authoritative model state to generator processes.
- The adapter owns scheduler/process execution state only; authoritative simulation state remains with the application.
- advance_to(horizon) uses the environment's inclusive horizon semantics.
- State export/import are not supported; live scheduler switching is not implemented.

## Implementation and tests

- Environment: implementations/python/src/process_des.py.
- Runtime adapter: implementations/python/src/simpy_process_scheduler_adapter.py.
- Environment tests: implementations/python/tests/test_process_des.py.
- Runtime contract tests: implementations/python/tests/test_simpy_process_scheduler_adapter.py.

Tests cover timeout suspension/resumption, same-time ordering, event waits and values, already-triggered events, single-fire behaviour, zero timeouts, invalid inputs, unsupported yields, cross-environment events, fail-stop behaviour, backward run horizons, runtime registration, explicit selection, independent per-run environments, and error propagation.

## Deliberate limitations

- This prototype models process suspension/resumption and timeouts/events, not a full SimPy-compatible API.
- There is no resource contention, stores, containers, interrupts, priorities, process cancellation or event defusing.
- Event callbacks are not exposed; waiting processes resume through the environment queue.
- There is no stochastic behaviour, concurrent execution, continuous-process solver or persistence.
- The process provider is an integration seam, not a production social-model process mapping.
- No performance result or cross-scheduler comparison is reported.

## Verification — 25 December 2026

The following checks completed successfully against the implementation branch before review:

- Dedicated SimPy process DES workflow run 51744796829: 16 environment tests plus 10 runtime-adapter tests passed (26 total); Ruff lint and format passed; source/test compilation passed.
- Full Python CI run 51744890473: 627 tests passed; 100.00% line coverage and 100.00% branch coverage; source/test compilation passed.
- Shared Python Code Quality run 51744890460: Ruff lint and changed-file formatting passed.

These results are engineering verification, not a performance comparison, full SimPy compatibility claim, or scientific validation.

This adapter is one supported execution strategy, not a proposed winning scheduler. It does not alter the scheduler-neutral model state contract and does not imply live switching.
