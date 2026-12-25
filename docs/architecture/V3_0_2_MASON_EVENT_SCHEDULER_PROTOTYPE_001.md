# V3.0.2 Scheduler Prototype 2 — MASON-Style Event Scheduler

**Document ID:** V3-ARCH-SCHED-P2-001  
**Status:** Initial implementation; experimental prototype  
**Branch:** v3.0.2-mason-event-scheduler-prototype  
**Date:** 23 December 2026

## Purpose

Prototype 2 explores a discrete-event scheduler based on a priority queue. Unlike the fixed-step baseline, model time advances directly to the next scheduled event. The implementation is independently inspectable and does not depend on MASON.

## Initial semantics

- Model time is a finite integer or floating-point value, initially zero.
- One-off events are scheduled at absolute model times.
- Recurring events use a positive interval and fixed-rate scheduling from the prior scheduled time.
- The run horizon is inclusive: all events due at or before the requested horizon execute.
- Equal-time events execute by integer priority (lower value first), then insertion sequence.
- Events may be cancelled or rescheduled. Invalidated heap entries are ignored lazily.
- A callback may cancel or reschedule its own handle.
- Callback failure puts the scheduler into a fail-stop state; partial callback side effects are not rolled back.

## Implementation and tests

Implementation: implementations/python/src/event_scheduler.py.
Tests: implementations/python/tests/test_event_scheduler.py.

The initial tests exercise time/priority/insertion ordering, inclusive run horizons, same-time child events, cancellation, rescheduling, recurring events, self-cancellation and self-rescheduling, invalid inputs, backward-time rejection, inactive handles, callback failure and re-entrant execution.

## Deliberate design choices and limitations

- Priority ordering is explicit and deterministic; it is not randomised.
- Recurring events are fixed-rate, not fixed-delay.
- Same-time events scheduled by a callback are eligible during the same run. A callback that continually schedules another event at the current time can prevent the run from reaching its horizon; no arbitrary event cap is imposed.
- Cancellation uses lazy heap invalidation. The heap may temporarily contain stale entries; no compaction policy has yet been added.
- Time is numeric rather than tied to the fixed-step integer tick representation. This is a prototype distinction, not a decision about the eventual SDS time model.
- There is no stochastic tie-breaking, persistence/checkpointing, concurrency or continuous-process solver.
- No performance result is reported yet.

## Status

The MASON-style event scheduler prototype is integrated with the V3.0.2 runtime registry through a dedicated adapter. Automated CI has passed for the prototype and adapter. The pull request is prepared for review; it has not been merged. No conclusion about relative scheduler quality is drawn.


## Verification and test refinement — 23 December 2026

Initial CI exposed import-formatting issues and then a test expectation mismatch around negative event times. Those issues were corrected. The test suite was also strengthened to verify that event handles cannot be used across scheduler instances, large integer times are accepted safely, and rescheduling a recurring event preserves its recurrence unless it is cancelled. The subsequent CI run passed; see the verification section below.


## CI verification — 23 December 2026

GitHub Actions run **51302073728** completed successfully. Ruff lint passed, all **22 contract tests passed**, and source/test compilation passed. This establishes the initial implementation's automated engineering checks only; it is not a performance result, external review or scientific validation.


## Runtime integration — 25 December 2026

The runtime integration is provided by
`implementations/python/src/mason_event_scheduler_adapter.py`.

- `MasonEventSchedulerBackend` implements the scheduler-neutral runtime
  backend contract from `scheduler_runtime.py`.
- The application supplies an event provider that receives authoritative
  simulation state and a fresh `EventScheduler`, then registers the events
  and recurring activities required by that run.
- The adapter advances to absolute, inclusive model-time horizons and exposes
  the native scheduler clock through `current_time`.
- The runtime registry identifies this implementation as `mason_event`.
  The registry default remains an application configuration; the helper
  defaults to the existing `fixed_step` default identifier so the application
  can register the other available adapters before creating runs.
- Each run receives its own backend and native event scheduler instance.
- State export/import are not implemented or claimed. Live scheduler
  switching is not implemented. The adapter does not make scheduler-specific
  state authoritative and does not claim full integration with the social
  model's production event sources.

Adapter contract tests cover initialization, absolute horizon advancement,
provider/state separation, native priority order, recurring event cancellation,
runtime registration and explicit selection, independent per-run instances,
factory validation and the absence of state-transfer claims.

## Integration verification — 25 December 2026

On code commit `0914258c497c6f231f94630124301c2c838d763d`:

- Dedicated MASON prototype and adapter workflow: **36 passed**; Ruff lint and
  formatting passed; source and test compilation passed.
- Shared Python Code Quality workflow: Ruff lint and formatting passed.
- Full Python CI: **600 passed**, **100.00% line coverage**, **100.00% branch
  coverage**, and source/test compilation passed.

These checks establish engineering verification for the tested revision.
They do not establish performance superiority, scientific validity, live
scheduler switching, or complete social-model integration.
